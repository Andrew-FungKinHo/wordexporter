from docx.shared import Pt

from .base import RenderContext


class SignatureComponent:
    """Two-party sign-off. Lines are bottom-bordered cells so they survive Word re-flow."""

    name = "Signature"

    def __init__(self, with_po: bool = False):
        self.with_po = with_po

    def render(self, ctx: RenderContext) -> None:
        s, p = ctx.styler, ctx.project
        s.paragraph()
        s.heading("Authorization", 2)
        s.paragraph("Please sign and return one copy to confirm acceptance of this proposal.")
        cols = ["Client", "Date Accepted"] + (["Purchase Order No."] if self.with_po else [])
        widths = [3.0, 1.75, 1.75] if self.with_po else [3.5, 3.0]

        firm = s.table(2, 2, [3.5, 3.0])
        s.cell(firm.cell(0, 0), p.prepared_by.name)
        s.cell(firm.cell(0, 1), p.date.isoformat() if p.date else None)
        for c in firm.rows[0].cells:
            s.cell_rule(c, bottom=True)
        firm.cell(1, 0).paragraphs[0].add_run(f"{p.prepared_by.contact or 'Principal'}, per {ctx.firm.name}").font.size = s.theme.small
        firm.cell(1, 1).paragraphs[0].add_run("Date").font.size = s.theme.small

        s.paragraph().paragraph_format.space_after = Pt(24)
        client = s.table(2, len(cols), widths)
        for i, label in enumerate(cols):
            s.cell_rule(client.cell(0, i), bottom=True)
            client.cell(0, i).paragraphs[0].paragraph_format.space_before = Pt(18)
            r = client.cell(1, i).paragraphs[0].add_run(label)
            r.font.size = s.theme.small
