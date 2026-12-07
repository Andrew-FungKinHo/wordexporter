from decimal import Decimal

from .. import prosemirror
from ..styler import money
from .base import RenderContext


class AsaDescriptionComponent:
    """Additional Services Authorization: what changed, and what it costs."""

    name = "Additional services"

    def render(self, ctx: RenderContext) -> None:
        s, asa = ctx.styler, ctx.project.asa
        if asa is None:
            s.placeholder_notice("No additional services recorded for this project")
            ctx.warn("Project has no ASA data")
            return
        p = s.paragraph()
        p.add_run("ASA No. ").bold = True
        s.value_or_placeholder(p, asa.number)
        s.paragraph("The services outlined below are additional to those already approved by the Client. "
                    "This work will commence immediately on receipt of the Client's authorization below.")
        s.heading("Description of Services", 2)
        if prosemirror.is_empty(asa.description):
            s.placeholder_notice("Description not yet written")
            ctx.warn("Empty ASA description")
        else:
            prosemirror.render(ctx.doc, asa.description, warnings=ctx.warnings)

        t = s.table(len(asa.items) + 2, 2, [4.5, 2.0])
        s.header_cell(t.cell(0, 0), "Item")
        s.header_cell(t.cell(0, 1), "Fixed Fee", right=True)
        total: Decimal | None = Decimal(0)
        for i, item in enumerate(asa.items, start=1):
            s.cell(t.cell(i, 0), item.discipline)
            s.cell(t.cell(i, 1), money(item.fee) if item.fee is not None else None, right=True)
            s.row_rule(t, i)
            total = None if (total is None or item.fee is None) else total + item.fee
        last = len(asa.items) + 1
        s.cell(t.cell(last, 0), "TOTAL", bold=True)
        s.cell(t.cell(last, 1), money(total) if total is not None and asa.items else None, right=True, bold=True)
        s.paragraph()
        s.paragraph("Our fee for this work will be as indicated above plus reimbursable expenses and applicable taxes.",
                    muted=True)
