import { useCallback, useEffect, useRef, useState } from "react";
import { DocxPreview } from "~/components/DocxPreview";
import { Label, MoneyField, Section, TextField } from "~/components/fields";
import { RichTextEditor } from "~/components/RichTextEditor";
import { download, generateDocument, getProject, saveProject, type GeneratedDoc } from "~/lib/api";
import { estimateSummary, money, phasesTotal, phaseTotal } from "~/lib/money";
import { DOCUMENT_TYPES, type DocumentType, type Project } from "~/lib/types";
import type { Route } from "./+types/project";

export async function clientLoader({ params }: Route.ClientLoaderArgs) {
  return { project: await getProject(params.projectId) };
}

type SaveState = "saved" | "dirty" | "saving" | "error";

/** Debounced autosave. Export always reads the *last saved* record, so `flush()` runs first. */
function useAutosave(project: Project) {
  const [state, setState] = useState<SaveState>("saved");
  const [version, setVersion] = useState(0);
  const latest = useRef(project);
  const timer = useRef<ReturnType<typeof setTimeout>>(undefined);
  const first = useRef(true);

  const flush = useCallback(async () => {
    clearTimeout(timer.current);
    setState("saving");
    try {
      await saveProject(latest.current);
      setState("saved");
      setVersion((v) => v + 1);
    } catch {
      setState("error");
    }
  }, []);

  useEffect(() => {
    latest.current = project;
    if (first.current) { first.current = false; return; }
    setState("dirty");
    clearTimeout(timer.current);
    timer.current = setTimeout(flush, 600);
  }, [project, flush]);

  return { state, version, flush, isDirty: () => state !== "saved" };
}

export default function ProjectPage({ loaderData }: Route.ComponentProps) {
  // Re-mount the editor tree when switching projects.
  return <Editor key={loaderData.project.id} initial={loaderData.project} />;
}

function Editor({ initial }: { initial: Project }) {
  const [project, setProject] = useState(initial);
  const [docType, setDocType] = useState<DocumentType>(initial.estimate ? "bid_proposal" : "fee_proposal");
  const [preview, setPreview] = useState<GeneratedDoc | null>(null);
  const [exporting, setExporting] = useState(false);
  const [toast, setToast] = useState<string | null>(null);
  const save = useAutosave(project);

  const update = (fn: (draft: Project) => void) =>
    setProject((p) => { const next = structuredClone(p); fn(next); return next; });

  // Live preview: regenerate the real .docx after every save.
  useEffect(() => {
    let cancelled = false;
    generateDocument(project.id, docType).then((d) => !cancelled && setPreview(d)).catch(() => {});
    return () => { cancelled = true; };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [save.version, docType, project.id]);

  async function exportToWord() {
    setExporting(true);
    try {
      if (save.isDirty()) await save.flush();
      const doc = await generateDocument(project.id, docType);
      download(doc.blob, doc.filename);
      setPreview(doc);
      setToast(`${doc.filename} exported in ${doc.ms} ms`);
      setTimeout(() => setToast(null), 3500);
    } catch (e) {
      setToast(String(e));
    } finally {
      setExporting(false);
    }
  }

  const total = phasesTotal(project);
  const est = project.estimate ? estimateSummary(project.estimate) : null;

  return (
    <div className="flex min-h-screen flex-col">
      <header className="sticky top-0 z-20 flex items-center gap-4 border-b border-slate-200 bg-white/85 px-8 py-3 backdrop-blur">
        <div className="min-w-0">
          <div className="text-[11px] text-slate-400">Projects / {project.number}</div>
          <h1 className="truncate text-base font-semibold">{project.name}</h1>
        </div>
        <SaveBadge state={save.state} />
      </header>

      <div className="grid flex-1 grid-cols-1 gap-6 px-8 py-6 xl:grid-cols-[minmax(0,1fr)_480px]">
        {/* ---------------- editing surface ---------------- */}
        <div className="flex min-w-0 flex-col gap-5">
          <Section id="info" title="Project information">
            <div className="grid grid-cols-2 gap-3">
              <TextField id="field-client" label="Client" value={project.client.name} onChange={(v) => update((d) => { d.client.name = v; })} />
              <TextField label="Attention" value={project.client.contact} onChange={(v) => update((d) => { d.client.contact = v; })} />
              <TextField label="Project No." value={project.number} onChange={(v) => update((d) => { d.number = v; })} />
              <TextField label="Date" value={project.date} onChange={(v) => update((d) => { d.date = v; })} placeholder="YYYY-MM-DD" />
              <TextField className="col-span-2" label="Project address" value={project.address} onChange={(v) => update((d) => { d.address = v; })} />
              <TextField className="col-span-2" multiline label="Description" value={project.description} onChange={(v) => update((d) => { d.description = v; })} />
            </div>
          </Section>

          <Section id="scope" title="Scope of work & fees"
            aside={!project.estimate && <span className="text-sm tabular-nums text-slate-500">Total <b className="text-slate-900">{total == null ? "incomplete" : money(total)}</b></span>}>
            <div className="flex flex-col gap-4">
              {project.phases.map((ph, i) => (
                <div key={ph.id} id={`phase-${ph.id}`} className={`rounded-lg border border-slate-100 p-3 transition ${ph.included ? "" : "opacity-50"}`}>
                  <div className="mb-2 flex items-center gap-3">
                    <input type="checkbox" checked={ph.included} title="Include in proposal"
                      onChange={(e) => update((d) => { d.phases[i].included = e.target.checked; })}
                      className="size-4 accent-[#3559ff]" />
                    <input value={ph.name} onChange={(e) => update((d) => { d.phases[i].name = e.target.value; })}
                      className="min-w-0 flex-1 bg-transparent text-sm font-semibold outline-none" />
                    {!project.estimate && (ph.quantity != null ? (
                      <div className="flex items-center gap-1.5 text-sm text-slate-500">
                        <input value={ph.quantity} inputMode="numeric"
                          onChange={(e) => update((d) => { d.phases[i].quantity = Number(e.target.value) || 0; })}
                          className="w-12 rounded-md border border-slate-200 px-2 py-1.5 text-right tabular-nums" />
                        @
                        <MoneyField className="w-28" value={ph.unit_rate} onChange={(v) => update((d) => { d.phases[i].unit_rate = v; })} />
                        <span className="w-24 text-right tabular-nums text-slate-900">{money(phaseTotal(ph))}</span>
                      </div>
                    ) : (
                      <MoneyField id={`fee-${ph.id}`} className="w-36" value={ph.fee} onChange={(v) => update((d) => { d.phases[i].fee = v; })} />
                    ))}
                  </div>
                  <RichTextEditor value={ph.scope} onChange={(doc) => update((d) => { d.phases[i].scope = doc; })} />
                </div>
              ))}
            </div>
          </Section>

          {project.consultants.length > 0 && (
            <Section id="consultants" title="Sub-consultants">
              <div className="flex flex-col gap-2">
                {project.consultants.map((c, i) => (
                  <div key={i} className="grid grid-cols-[1fr_1.4fr_9rem] items-center gap-2">
                    <span className="text-sm text-slate-700">{c.discipline}</span>
                    <TextField value={c.firm} onChange={(v) => update((d) => { d.consultants[i].firm = v; })} />
                    <MoneyField value={c.fee} onChange={(v) => update((d) => { d.consultants[i].fee = v; })} />
                  </div>
                ))}
                <label className="mt-2 flex items-center gap-2 text-sm text-slate-600">
                  <input type="checkbox" className="size-4 accent-[#3559ff]" checked={project.admin_fee_pct != null}
                    onChange={(e) => update((d) => { d.admin_fee_pct = e.target.checked ? 5 : null; })} />
                  Apply 5% administration fee <span className="text-slate-400">(table is skipped when off)</span>
                </label>
              </div>
            </Section>
          )}

          {project.estimate && (
            <Section id="estimate" title="Estimate (CSI MasterFormat)"
              aside={<span className="text-sm tabular-nums text-slate-500">Bid total <b className="text-slate-900">{est ? money(est.total) : "incomplete"}</b></span>}>
              <div className="flex flex-col gap-1.5">
                {project.estimate.lines.map((l, i) => (
                  <div key={i} id={`div-${l.division}`} className="grid grid-cols-[3rem_1fr_10rem] items-center gap-2">
                    <span className="font-mono text-xs text-slate-400">{l.division}</span>
                    <span className="text-sm text-slate-700">{l.description}</span>
                    <MoneyField value={l.cost} onChange={(v) => update((d) => { d.estimate!.lines[i].cost = v; })} />
                  </div>
                ))}
              </div>
              {est && (
                <dl className="mt-4 grid grid-cols-[1fr_auto] gap-x-6 gap-y-1 border-t border-slate-100 pt-3 text-sm tabular-nums">
                  <dt className="text-slate-500">Direct cost</dt><dd className="text-right">{money(est.subtotal)}</dd>
                  <dt className="text-slate-500">General conditions ({project.estimate.markups.general_conditions_pct}%)</dt><dd className="text-right">{money(est.gc)}</dd>
                  <dt className="text-slate-500">OH&P ({project.estimate.markups.overhead_profit_pct}%)</dt><dd className="text-right">{money(est.ohp)}</dd>
                  <dt className="text-slate-500">Contingency ({project.estimate.markups.contingency_pct}%)</dt><dd className="text-right">{money(est.cont)}</dd>
                  <dt className="text-slate-500">Bond ({project.estimate.markups.bond_pct}%)</dt><dd className="text-right">{money(est.bond)}</dd>
                  <dt className="font-semibold">Total bid price</dt><dd className="text-right font-semibold">{money(est.total)}</dd>
                </dl>
              )}
            </Section>
          )}

          {project.asa && (
            <Section id="asa" title="Additional Services Authorization">
              <div className="mb-3 w-40"><TextField label="ASA No." value={project.asa.number} onChange={(v) => update((d) => { d.asa!.number = v; })} /></div>
              <Label>Description of services</Label>
              <RichTextEditor value={project.asa.description} onChange={(doc) => update((d) => { d.asa!.description = doc; })} />
              <div className="mt-3 flex flex-col gap-2">
                {project.asa.items.map((it, i) => (
                  <div key={i} className="grid grid-cols-[1fr_9rem] items-center gap-2">
                    <span className="text-sm text-slate-700">{it.discipline}</span>
                    <MoneyField value={it.fee} onChange={(v) => update((d) => { d.asa!.items[i].fee = v; })} />
                  </div>
                ))}
              </div>
            </Section>
          )}
        </div>

        {/* ---------------- export rail ---------------- */}
        <aside className="xl:sticky xl:top-[72px] xl:h-[calc(100vh-96px)]">
          <div className="flex h-full flex-col rounded-xl border border-slate-200 bg-white shadow-[0_1px_2px_rgb(15_23_42/0.04)]">
            <div className="border-b border-slate-100 p-4">
              <Label>Document type</Label>
              <div className="grid grid-cols-3 gap-1 rounded-lg bg-slate-100 p-1">
                {DOCUMENT_TYPES.map((t) => (
                  <button key={t.value} title={t.hint} onClick={() => setDocType(t.value)}
                    className={`rounded-md px-2 py-1.5 text-xs font-medium transition ${docType === t.value ? "bg-white text-slate-900 shadow-sm" : "text-slate-500 hover:text-slate-700"}`}>
                    {t.label}
                  </button>
                ))}
              </div>
              <button onClick={exportToWord} disabled={exporting}
                className="mt-3 flex w-full items-center justify-center gap-2 rounded-lg bg-brand px-4 py-2.5 text-sm font-semibold text-white shadow-sm transition hover:bg-brand-600 active:scale-[0.99] disabled:opacity-60">
                <WordIcon /> {exporting ? "Generating…" : "Export to Word"}
              </button>
              <Warnings warnings={preview?.warnings ?? []} project={project} />
            </div>
            <div className="flex items-center justify-between px-4 pt-3 text-[11px] text-slate-400">
              <span>Live preview · rendered from the real .docx</span>
              {preview && <span className="tabular-nums">{preview.ms} ms</span>}
            </div>
            <div className="min-h-0 flex-1 overflow-y-auto bg-slate-50/70 p-4">
              <DocxPreview blob={preview?.blob ?? null} />
            </div>
          </div>
        </aside>
      </div>

      {toast && (
        <div className="fixed bottom-6 left-1/2 z-30 -translate-x-1/2 rounded-lg bg-slate-900 px-4 py-2.5 text-sm text-white shadow-lg">
          <span className="mr-2 text-emerald-400">✓</span>{toast}
        </div>
      )}
    </div>
  );
}

function SaveBadge({ state }: { state: SaveState }) {
  const map = {
    saved: ["bg-emerald-500", "Saved"], dirty: ["bg-amber-400", "Unsaved changes"],
    saving: ["bg-sky-500 animate-pulse", "Saving…"], error: ["bg-rose-500", "Save failed"],
  } as const;
  const [dot, label] = map[state];
  return <span className="ml-auto flex items-center gap-2 text-xs text-slate-500"><span className={`size-2 rounded-full ${dot}`} />{label}</span>;
}

/** Each export warning links back to the field that caused it. */
function Warnings({ warnings, project }: { warnings: string[]; project: Project }) {
  if (!warnings.length) return <p className="mt-3 text-xs text-emerald-600">✓ Client-ready: no missing data</p>;
  const target = (w: string) => {
    const phase = project.phases.find((p) => w.endsWith(`: ${p.name}`));
    if (phase) return w.startsWith("Missing fee") ? `fee-${phase.id}` : `phase-${phase.id}`;
    const div = w.match(/Division (\d+)/)?.[1];
    if (div) return `div-${div}`;
    return w.includes("ASA") ? "asa" : "info";
  };
  const go = (id: string) => {
    const el = document.getElementById(id);
    el?.scrollIntoView({ behavior: "smooth", block: "center" });
    if (el instanceof HTMLInputElement) el.focus();
    el?.animate([{ boxShadow: "0 0 0 4px rgb(53 89 255 / .35)" }, { boxShadow: "0 0 0 0 transparent" }], { duration: 1200 });
  };
  return (
    <div className="mt-3 rounded-lg border border-amber-200 bg-amber-50 p-3">
      <div className="mb-1 text-xs font-semibold text-amber-800">
        {warnings.length} item{warnings.length > 1 ? "s" : ""} will export as placeholders
      </div>
      <ul className="flex flex-col gap-0.5">
        {warnings.map((w) => (
          <li key={w}>
            <button onClick={() => go(target(w))} className="text-left text-xs text-amber-900 underline-offset-2 hover:underline">{w} →</button>
          </li>
        ))}
      </ul>
    </div>
  );
}

function WordIcon() {
  return (
    <svg viewBox="0 0 24 24" className="size-4" fill="none" stroke="currentColor" strokeWidth={2} strokeLinecap="round" strokeLinejoin="round">
      <path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z" /><path d="M14 3v5h5" /><path d="m8.5 12 1.2 5 1.8-4 1.8 4 1.2-5" />
    </svg>
  );
}
