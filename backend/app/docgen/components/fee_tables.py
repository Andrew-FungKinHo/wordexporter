from ..calc import phases_total
from ..styler import money
from .base import RenderContext


class FeeTablesComponent:
    """PROPOSAL – fixed fee per phase, unit-priced phases shown as '32 @ $1,000', and a total."""

    name = "Fee table"

    def render(self, ctx: RenderContext) -> None:
        s = ctx.styler
        s.section_heading(f"Proposal – {ctx.discipline}")
        s.paragraph("Fixed Fees", muted=True)
        phases = [ph for ph in ctx.project.phases if ph.included]
        t = s.table(len(phases) + 2, 2, [4.5, 2.0])
        s.header_cell(t.cell(0, 0), "Phase")
        s.header_cell(t.cell(0, 1), "Fixed Fee", right=True)
        for i, ph in enumerate(phases, start=1):
            s.cell(t.cell(i, 0), ph.name)
            if ph.quantity is not None and ph.unit_rate is not None:
                value = f"{ph.quantity} @ {money(ph.unit_rate)}"
            else:
                value = money(ph.fee) if ph.fee is not None else None
                if value is None:
                    ctx.warn(f"Missing fee: {ph.name}")
            s.cell(t.cell(i, 1), value, right=True)
            s.row_rule(t, i)
        total = phases_total(ctx.project)
        last = len(phases) + 1
        s.cell(t.cell(last, 0), "TOTAL", bold=True)
        s.cell(t.cell(last, 1), money(total) if total is not None else None, right=True, bold=True)
        s.row_rule(t, last, top=True, bottom=False, size=12)
        s.paragraph()
        s.paragraph("Our fees are exclusive of reimbursable expenses and applicable taxes.", muted=True)
