import type { DocumentType, Project } from "./types";

export async function listProjects(): Promise<{ id: string; name: string; number: string | null }[]> {
  const r = await fetch("/api/projects");
  if (!r.ok) throw new Response("Backend unavailable – is FastAPI running on :8000?", { status: 503 });
  return r.json();
}

export async function getProject(id: string): Promise<Project> {
  const r = await fetch(`/api/projects/${id}`);
  if (!r.ok) throw new Response("Project not found", { status: r.status });
  return r.json();
}

export async function saveProject(p: Project): Promise<Project> {
  const r = await fetch(`/api/projects/${p.id}`, {
    method: "PUT", headers: { "content-type": "application/json" }, body: JSON.stringify(p),
  });
  if (!r.ok) throw new Error(`Save failed (${r.status})`);
  return r.json();
}

export interface GeneratedDoc { blob: Blob; filename: string; warnings: string[]; ms: number }

export async function generateDocument(projectId: string, type: DocumentType): Promise<GeneratedDoc> {
  const t0 = performance.now();
  const r = await fetch("/api/documents", {
    method: "POST", headers: { "content-type": "application/json" },
    body: JSON.stringify({ project_id: projectId, document_type: type }),
  });
  if (!r.ok) throw new Error(`Export failed (${r.status})`);
  const blob = await r.blob();
  const cd = r.headers.get("content-disposition") ?? "";
  const filename = decodeURIComponent(cd.match(/filename\*=UTF-8''(.+)$/)?.[1] ?? "document.docx");
  const warnings = JSON.parse(decodeURIComponent(r.headers.get("x-document-warnings") ?? "%5B%5D"));
  return { blob, filename, warnings, ms: Math.round(performance.now() - t0) };
}

export function download(blob: Blob, filename: string) {
  const url = URL.createObjectURL(blob);
  const a = Object.assign(document.createElement("a"), { href: url, download: filename });
  a.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}
