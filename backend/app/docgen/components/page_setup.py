from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.shared import Inches

from .base import RenderContext


class PageSetupComponent:
    """Letter page, margins, and a running header: address / project no. / date ... Page X of Y."""

    name = "Page setup"

    def render(self, ctx: RenderContext) -> None:
        s, p = ctx.styler, ctx.project
        section = ctx.doc.sections[0]
        section.page_width, section.page_height = Inches(8.5), Inches(11)
        for side in ("left_margin", "right_margin"):
            setattr(section, side, Inches(1))
        section.top_margin = section.bottom_margin = Inches(0.9)
        section.different_first_page_header_footer = True  # cover page stays clean

        header = section.header.paragraphs[0]
        header.paragraph_format.tab_stops.add_tab_stop(Inches(6.5), WD_TAB_ALIGNMENT.RIGHT)
        for i, value in enumerate([p.address, f"Project No. {p.number}" if p.number else None,
                                   p.date.isoformat() if p.date else None]):
            if i:
                header.add_run("  /  ").font.color.rgb = s.theme.muted
            run = s.value_or_placeholder(header, value)
            run.font.size = s.theme.small
            if i == 0 and value:
                run.font.color.rgb = s.theme.primary
        header.add_run("\tPage ").font.size = s.theme.small
        s.add_field(header, "PAGE")
        header.add_run(" of ").font.size = s.theme.small
        s.add_field(header, "NUMPAGES")

        for footer in (section.footer, section.first_page_footer):
            f = footer.paragraphs[0]
            f.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            r = f.add_run(ctx.firm.name.upper())
            r.bold, r.font.size, r.font.color.rgb = True, s.theme.small, s.theme.primary
