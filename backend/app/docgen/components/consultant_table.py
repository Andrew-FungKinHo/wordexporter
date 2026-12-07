from ..calc import admin_fee, consultants_total
from ..styler import money
from .base import RenderContext


class ConsultantTableComponent:
    name = "Consultant table"

    def render(self, ctx: RenderContext) -> None:
        s, p = ctx.styler, ctx.project
        if not p.consultants:
            return  # optional section: absent data means absent section, not an error
        s.heading("Sub-Consultants", 2)
        t = s.table(len(p.consultants) + 2, 3, [2.2, 2.6, 1.7])
        for col, h in enumerate(("Discipline", "Firm", "Fee")):
            s.header_cell(t.cell(0, col), h, right=col == 2)
        for i, c in enumerate(p.consultants, start=1):
            s.cell(t.cell(i, 0), c.discipline)
            s.cell(t.cell(i, 1), c.firm)
            s.cell(t.cell(i, 2), money(c.fee) if c.fee is not None else None, right=True)
            s.row_rule(t, i)
        last = len(p.consultants) + 1
        total = consultants_total(p)
        s.cell(t.cell(last, 0), "Consultants subtotal", bold=True)
        s.cell(t.cell(last, 2), money(total) if total is not None else None, right=True, bold=True)


class AdministrationFeeTableComponent:
    name = "Administration fee"

    def render(self, ctx: RenderContext) -> None:
        s, p = ctx.styler, ctx.project
        if not p.consultants or p.admin_fee_pct is None:
            return  # admin fee not applied to this proposal: skip the table entirely
        s.heading("Administration Fee", 2)
        t = s.table(1, 2, [4.5, 2.0])
        s.cell(t.cell(0, 0), f"Coordination of sub-consultants ({p.admin_fee_pct}% of consultant fees)")
        fee = admin_fee(p)
        s.cell(t.cell(0, 1), money(fee) if fee is not None else None, right=True)
        s.row_rule(t, 0)
