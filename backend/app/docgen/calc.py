"""Pure money maths, kept out of rendering so it can be unit-tested on its own."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal

from ..models import Estimate, Project

CENT = Decimal("0.01")


def _r(v: Decimal) -> Decimal:
    return v.quantize(CENT, rounding=ROUND_HALF_UP)


def phases_total(project: Project) -> Decimal | None:
    """None if any included phase is missing a fee, so a wrong total is never printed."""
    totals = [p.total for p in project.phases if p.included]
    if any(t is None for t in totals):
        return None
    return sum(totals, Decimal(0))


def consultants_total(project: Project) -> Decimal | None:
    fees = [c.fee for c in project.consultants]
    if any(f is None for f in fees):
        return None
    return sum(fees, Decimal(0))


def admin_fee(project: Project) -> Decimal | None:
    base = consultants_total(project)
    if base is None or project.admin_fee_pct is None:
        return None
    return _r(base * project.admin_fee_pct / 100)


@dataclass
class EstimateSummary:
    subtotal: Decimal | None
    general_conditions: Decimal | None
    overhead_profit: Decimal | None
    contingency: Decimal | None
    bond: Decimal | None
    total: Decimal | None
    by_division: dict[str, Decimal | None]


def summarize_estimate(est: Estimate) -> EstimateSummary:
    by_div: dict[str, Decimal | None] = {}
    for line in est.lines:
        cur = by_div.get(line.division, Decimal(0))
        by_div[line.division] = None if (cur is None or line.cost is None) else cur + line.cost
    if not est.lines or any(v is None for v in by_div.values()):
        return EstimateSummary(None, None, None, None, None, None, by_div)

    m = est.markups
    subtotal = sum(by_div.values(), Decimal(0))
    gc = _r(subtotal * m.general_conditions_pct / 100)
    # OH&P applies on cost + general conditions; contingency on that; bond on the lot.
    ohp = _r((subtotal + gc) * m.overhead_profit_pct / 100)
    cont = _r((subtotal + gc + ohp) * m.contingency_pct / 100)
    bond = _r((subtotal + gc + ohp + cont) * m.bond_pct / 100)
    return EstimateSummary(subtotal, gc, ohp, cont, bond, subtotal + gc + ohp + cont + bond, by_div)
