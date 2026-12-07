import type { Estimate, Phase, Project } from "./types";

const opts = { style: "currency", currency: "CAD", currencyDisplay: "narrowSymbol" } as const;
const whole = new Intl.NumberFormat("en-CA", { ...opts, maximumFractionDigits: 0 });
const cents = new Intl.NumberFormat("en-CA", { ...opts, minimumFractionDigits: 2 });
/** Same rules as the Word output: whole dollars when exact, cents otherwise, deducts in brackets. */
export function money(v: number | null | undefined) {
  if (v == null) return "—";
  const s = (Number.isInteger(v) ? whole : cents).format(Math.abs(v));
  return v < 0 ? `(${s})` : s;
}
const r2 = (v: number) => Math.round(v * 100) / 100;

export const phaseTotal = (p: Phase) =>
  p.quantity != null && p.unit_rate != null ? p.quantity * p.unit_rate : p.fee;

/** Same rule as the backend: if anything is missing, there is no total (never show a wrong number). */
export function phasesTotal(project: Project): number | null {
  const t = project.phases.filter((p) => p.included).map(phaseTotal);
  return t.some((v) => v == null) ? null : t.reduce<number>((a, b) => a + (b as number), 0);
}

export function estimateSummary(est: Estimate) {
  const subtotal = est.lines.some((l) => l.cost == null) ? null : est.lines.reduce((a, l) => a + (l.cost ?? 0), 0);
  if (subtotal == null) return null;
  const m = est.markups;
  const gc = r2((subtotal * m.general_conditions_pct) / 100);
  const ohp = r2(((subtotal + gc) * m.overhead_profit_pct) / 100);
  const cont = r2(((subtotal + gc + ohp) * m.contingency_pct) / 100);
  const bond = r2(((subtotal + gc + ohp + cont) * m.bond_pct) / 100);
  return { subtotal, gc, ohp, cont, bond, total: subtotal + gc + ohp + cont + bond };
}
