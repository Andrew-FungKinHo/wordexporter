"""GC bid proposal sections (the Tyce-shaped document): CSI-division estimate, markups, alternates, exclusions."""

from ..calc import summarize_estimate
from ..styler import money
from .base import RenderContext

CSI = {
    "01": "General Requirements", "02": "Existing Conditions", "03": "Concrete", "04": "Masonry",
    "05": "Metals", "06": "Wood, Plastics & Composites", "07": "Thermal & Moisture Protection",
    "08": "Openings", "09": "Finishes", "21": "Fire Suppression", "22": "Plumbing", "23": "HVAC",
    "26": "Electrical", "31": "Earthwork", "32": "Exterior Improvements", "33": "Utilities",
}


class EstimateSummaryComponent:
    name = "Estimate summary"

    def render(self, ctx: RenderContext) -> None:
        s, est = ctx.styler, ctx.project.estimate
        s.section_heading("Bid Summary – Lump Sum Price")
        if est is None or not est.lines:
            s.placeholder_notice("No estimate has been prepared for this project yet")
            ctx.warn("Project has no estimate")
            return
        summary = summarize_estimate(est)
        divisions = sorted(summary.by_division)
        m = est.markups
        markup_rows = [
            (f"General Conditions ({m.general_conditions_pct}%)", summary.general_conditions),
            (f"Overhead & Profit ({m.overhead_profit_pct}%)", summary.overhead_profit),
            (f"Contingency ({m.contingency_pct}%)", summary.contingency),
            (f"Performance & Payment Bond ({m.bond_pct}%)", summary.bond),
        ]
        rows = len(divisions) + 1 + 1 + len(markup_rows) + 1
        t = s.table(rows, 3, [0.6, 4.0, 1.9])
        s.header_cell(t.cell(0, 0), "Div.")
        s.header_cell(t.cell(0, 1), "Description")
        s.header_cell(t.cell(0, 2), "Amount", right=True)
        r = 1
        for d in divisions:
            s.cell(t.cell(r, 0), d)
            s.cell(t.cell(r, 1), CSI.get(d, "Other"))
            amt = summary.by_division[d]
            if amt is None:
                ctx.warn(f"Division {d} has unpriced lines")
            s.cell(t.cell(r, 2), money(amt) if amt is not None else None, right=True)
            s.row_rule(t, r)
            r += 1
        s.cell(t.cell(r, 1), "Direct Cost Subtotal", bold=True)
        s.cell(t.cell(r, 2), money(summary.subtotal) if summary.subtotal is not None else None, right=True, bold=True)
        r += 1
        for label, val in markup_rows:
            s.cell(t.cell(r, 1), label)
            s.cell(t.cell(r, 2), money(val) if val is not None else None, right=True)
            r += 1
        s.cell(t.cell(r, 1), "TOTAL BID PRICE", bold=True)
        s.cell(t.cell(r, 2), money(summary.total) if summary.total is not None else None, right=True, bold=True)
        s.row_rule(t, r, top=True, bottom=False, size=12)


class AlternatesExclusionsComponent:
    name = "Alternates & exclusions"

    def render(self, ctx: RenderContext) -> None:
        s, est = ctx.styler, ctx.project.estimate
        if est is None:
            return
        if est.alternates:
            s.heading("Alternates", 2)
            t = s.table(len(est.alternates) + 1, 2, [4.5, 2.0])
            s.header_cell(t.cell(0, 0), "Alternate")
            s.header_cell(t.cell(0, 1), "Add / (Deduct)", right=True)
            for i, a in enumerate(est.alternates, start=1):
                s.cell(t.cell(i, 0), a.description)
                s.cell(t.cell(i, 1), money(a.cost) if a.cost is not None else None, right=True)
                s.row_rule(t, i)
        if est.exclusions:
            s.heading("Clarifications & Exclusions", 2)
            for e in est.exclusions:
                ctx.doc.add_paragraph(e, style="List Bullet")
