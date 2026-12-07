from docx.shared import Pt

from .base import RenderContext


class HeaderComponent:
    """Letterhead + title + project info block."""

    name = "Header"

    def __init__(self, title: str):
        self.title = title

    def render(self, ctx: RenderContext) -> None:
        s, p, f = ctx.styler, ctx.project, ctx.firm
        letterhead = s.paragraph()
        r = letterhead.add_run(f.name)
        r.bold, r.font.size, r.font.color.rgb = True, s.theme.heading1, s.theme.primary
        for line in (f.address, f.phone):
            meta = s.paragraph(line, muted=True)
            meta.paragraph_format.space_after = Pt(0)
        s.paragraph()
        s.title(self.title)

        rows = [
            ("Client", p.client.name, "Date", p.date.strftime("%B %-d, %Y") if p.date else None),
            ("Attention", p.client.contact, "Project No.", p.number),
            ("From", p.prepared_by.name, "Project", p.name),
        ]
        t = s.table(len(rows), 4, [1.0, 2.4, 1.0, 2.1])
        for i, (k1, v1, k2, v2) in enumerate(rows):
            for col, (k, v) in enumerate(((k1, v1), (k2, v2))):
                label = t.cell(i, col * 2).paragraphs[0].add_run(k)
                label.font.size, label.font.color.rgb = s.theme.small, s.theme.muted
                s.cell(t.cell(i, col * 2 + 1), v)
        if p.description:
            s.paragraph()
            s.paragraph(p.description)
