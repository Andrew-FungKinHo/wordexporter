import { NavLink, Outlet } from "react-router";
import { listProjects } from "~/lib/api";
import type { Route } from "./+types/workspace";

export async function clientLoader() {
  return { projects: await listProjects() };
}

export default function Workspace({ loaderData }: Route.ComponentProps) {
  return (
    <div className="flex min-h-screen">
      <aside className="sticky top-0 flex h-screen w-60 shrink-0 flex-col border-r border-slate-200 bg-white">
        <div className="flex items-center gap-2 px-5 py-5">
          <div className="grid size-7 place-items-center rounded-md bg-brand text-xs font-bold text-white">W</div>
          <div>
            <div className="text-sm font-semibold leading-tight">Word Exporter</div>
            <div className="text-[11px] text-slate-500">Proposal workspace</div>
          </div>
        </div>
        <div className="px-3 pb-2 text-[11px] font-medium uppercase tracking-wide text-slate-400">Projects</div>
        <nav className="flex flex-col gap-0.5 px-2">
          {loaderData.projects.map((p) => (
            <NavLink
              key={p.id} to={`/projects/${p.id}`}
              className={({ isActive }) =>
                `rounded-md px-3 py-2 text-sm transition ${isActive ? "bg-brand-50 text-brand-600" : "text-slate-600 hover:bg-slate-50"}`}
            >
              <div className="truncate font-medium">{p.name}</div>
              <div className="text-[11px] text-slate-400">{p.number}</div>
            </NavLink>
          ))}
        </nav>
        <div className="mt-auto border-t border-slate-100 p-4 text-[11px] leading-relaxed text-slate-400">
          React Router · Tiptap · FastAPI · python-docx
        </div>
      </aside>
      <main className="min-w-0 flex-1"><Outlet /></main>
    </div>
  );
}
