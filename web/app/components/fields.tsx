import type { ReactNode } from "react";

const base =
  "w-full rounded-md border border-slate-200 bg-white px-2.5 py-1.5 text-sm text-slate-900 outline-none transition placeholder:text-slate-300 focus:border-brand/60 focus:ring-3 focus:ring-brand/10";

export function Label({ children }: { children: ReactNode }) {
  return <span className="mb-1 block text-[11px] font-medium uppercase tracking-wide text-slate-500">{children}</span>;
}

export function TextField(props: {
  label?: string; value: string | null; onChange: (v: string | null) => void; placeholder?: string;
  multiline?: boolean; className?: string; id?: string;
}) {
  const missing = !props.value;
  const common = {
    id: props.id,
    value: props.value ?? "",
    placeholder: props.placeholder ?? "Not set – exports as ##",
    onChange: (e: { target: { value: string } }) => props.onChange(e.target.value || null),
    className: `${base} ${missing ? "border-dashed" : ""}`,
  };
  return (
    <label className={`block ${props.className ?? ""}`}>
      {props.label && <Label>{props.label}</Label>}
      {props.multiline ? <textarea rows={2} {...common} /> : <input {...common} />}
    </label>
  );
}

export function MoneyField(props: {
  value: number | null; onChange: (v: number | null) => void; label?: string; className?: string; id?: string;
}) {
  return (
    <label className={`block ${props.className ?? ""}`}>
      {props.label && <Label>{props.label}</Label>}
      <div className="relative">
        <span className="pointer-events-none absolute left-2.5 top-1/2 -translate-y-1/2 text-sm text-slate-400">$</span>
        <input
          id={props.id} inputMode="decimal" value={props.value ?? ""} placeholder="—"
          onChange={(e) => {
            const raw = e.target.value.replace(/[^0-9.-]/g, "");
            props.onChange(raw === "" ? null : Number(raw));
          }}
          className={`${base} pl-6 text-right tabular-nums ${props.value == null ? "border-dashed border-rose-300 bg-rose-50/40" : ""}`}
        />
      </div>
    </label>
  );
}

export function Section({ id, title, aside, children }: { id?: string; title: string; aside?: ReactNode; children: ReactNode }) {
  return (
    <section id={id} className="scroll-mt-24 rounded-xl border border-slate-200 bg-white p-5 shadow-[0_1px_2px_rgb(15_23_42/0.04)]">
      <div className="mb-4 flex items-baseline justify-between">
        <h2 className="text-sm font-semibold text-slate-900">{title}</h2>
        {aside}
      </div>
      {children}
    </section>
  );
}
