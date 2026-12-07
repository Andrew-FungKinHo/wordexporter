"""WordDocumentStyler: every visual decision goes through here, never through components.

Components describe *what* goes in the document; the styler decides *how it looks*.
"""

from __future__ import annotations

from decimal import Decimal

from docx.document import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt
from docx.table import Table, _Cell
from docx.text.paragraph import Paragraph
from docx.text.run import Run

from .theme import DEFAULT_THEME, DocumentTheme


def money(value: Decimal | None, missing: str = DEFAULT_THEME.missing) -> str:
    if value is None:
        return f"${missing}"
    q = value.quantize(Decimal("1")) if value == value.to_integral() else value.quantize(Decimal("0.01"))
    return f"(${-q:,})" if q < 0 else f"${q:,}"  # accounting style for deducts


class WordDocumentStyler:
    def __init__(self, doc: Document, theme: DocumentTheme = DEFAULT_THEME):
        self.doc = doc
        self.theme = theme
        self._apply_base_styles()

    # ---------- base styles (so Word's own style pane stays meaningful) ----------
    def _apply_base_styles(self) -> None:
        t = self.theme
        normal = self.doc.styles["Normal"]
        normal.font.name = t.font
        normal.font.size = t.body
        normal.element.rPr.rFonts.set(qn("w:eastAsia"), t.font)
        normal.paragraph_format.space_after = Pt(4)
        normal.paragraph_format.line_spacing = t.body_line_spacing

        for name, size, color in (
            ("Title", t.main_title, t.text),
            ("Heading 1", t.heading1, t.text),
            ("Heading 2", t.heading2, t.primary),
            ("Heading 3", t.heading3, t.text),
        ):
            style = self.doc.styles[name]
            style.font.name = t.font
            style.font.size = size
            style.font.bold = True
            style.font.color.rgb = color
            rpr = style.element.get_or_add_rPr()
            rfonts = rpr.find(qn("w:rFonts"))
            if rfonts is None:
                rfonts = OxmlElement("w:rFonts")
                rpr.append(rfonts)
            for attr in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
                rfonts.set(qn(attr), t.font)
            style.font.italic = False
            style.paragraph_format.space_before = Pt(10)
            style.paragraph_format.space_after = Pt(4)
            style.paragraph_format.keep_with_next = True

        for name in ("List Bullet", "List Bullet 2", "List Number", "List Number 2"):
            self.doc.styles[name].font.name = t.font
            self.doc.styles[name].font.size = t.body

        self._strip_theme_fonts_and_colors()
        self._normalize_bullets()

    def _strip_theme_fonts_and_colors(self) -> None:
        """The default template binds styles to theme fonts/colours (Cambria, accent blue).
        Theme attributes win over explicit ones in Word, so remove them and pin the brand."""
        styles_root = self.doc.styles.element
        theme_attrs = [qn(a) for a in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme")]
        for rfonts in styles_root.iter(qn("w:rFonts")):
            had_theme = any(rfonts.get(a) for a in theme_attrs)
            for a in theme_attrs:
                rfonts.attrib.pop(a, None)
            if had_theme:
                for a in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
                    rfonts.set(qn(a), self.theme.font)
        # Any remaining theme binding (border colours, table styles, fonts) -> explicit values.
        stray = [qn(a) for a in ("w:themeColor", "w:themeShade", "w:themeTint", "w:themeFill",
                                 "w:themeFillShade", "w:themeFillTint")] + theme_attrs
        for el in styles_root.iter():
            for a in stray:
                el.attrib.pop(a, None)
        # Document-wide default run font.
        rpr_default = styles_root.find(f"{qn('w:docDefaults')}/{qn('w:rPrDefault')}/{qn('w:rPr')}")
        if rpr_default is not None:
            rfonts = rpr_default.find(qn("w:rFonts"))
            if rfonts is None:
                rfonts = OxmlElement("w:rFonts")
                rpr_default.insert(0, rfonts)
            for a in theme_attrs:
                rfonts.attrib.pop(a, None)
            for a in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
                rfonts.set(qn(a), self.theme.font)

    def _normalize_bullets(self) -> None:
        """Replace Symbol/Wingdings private-use bullet glyphs with real Unicode in the brand font,
        so bullets render identically in Word, Google Docs, LibreOffice and browser previews."""
        numbering = self.doc.part.numbering_part.element
        glyphs = ["•", "–", "▪"]
        for lvl in numbering.iter(qn("w:lvl")):
            fmt = lvl.find(qn("w:numFmt"))
            if fmt is None or fmt.get(qn("w:val")) != "bullet":
                continue
            depth = int(lvl.get(qn("w:ilvl"), "0"))
            text = lvl.find(qn("w:lvlText"))
            if text is not None:
                text.set(qn("w:val"), glyphs[depth % len(glyphs)])
            rpr = lvl.find(qn("w:rPr"))
            if rpr is None:
                rpr = OxmlElement("w:rPr")
                lvl.append(rpr)
            for old in rpr.findall(qn("w:rFonts")):
                rpr.remove(old)
            rfonts = OxmlElement("w:rFonts")
            for a in ("w:ascii", "w:hAnsi", "w:cs"):
                rfonts.set(qn(a), self.theme.font)
            rfonts.set(qn("w:hint"), "default")
            rpr.insert(0, rfonts)

    # ---------- text ----------
    def title(self, text: str) -> Paragraph:
        p = self.doc.add_paragraph(text.upper(), style="Title")
        p.paragraph_format.space_after = Pt(8)
        # Word's built-in Title has a bottom border; replace it with the brand rule.
        self._bottom_border(p, self.theme.primary.__str__(), size=12)
        return p

    def heading(self, text: str, level: int = 1) -> Paragraph:
        return self.doc.add_paragraph(text, style=f"Heading {min(max(level, 1), 3)}")

    def section_heading(self, text: str) -> Paragraph:
        """'SCOPE OF WORK – ARCHITECTURAL SERVICES' style heading."""
        return self.heading(text.upper(), 1)

    def paragraph(self, text: str = "", *, muted: bool = False, align: str | None = None) -> Paragraph:
        p = self.doc.add_paragraph()
        if text:
            r = p.add_run(text)
            if muted:
                r.font.color.rgb = self.theme.muted
        if align == "right":
            p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        return p

    def value_or_placeholder(self, p: Paragraph, value: object | None, *, bold: bool = False) -> Run:
        """Write a value, or a red '##' placeholder. Missing data never crashes the export."""
        if value is None or value == "":
            r = p.add_run(self.theme.missing)
            r.font.color.rgb = self.theme.placeholder
            r.bold = True
            return r
        r = p.add_run(str(value))
        r.bold = bold
        return r

    def placeholder_notice(self, message: str) -> Paragraph:
        p = self.doc.add_paragraph()
        r = p.add_run(f"[{message}]")
        r.italic = True
        r.font.color.rgb = self.theme.placeholder
        return p

    # ---------- tables ----------
    def table(self, rows: int, cols: int, widths_in: list[float]) -> Table:
        from docx.shared import Inches

        table = self.doc.add_table(rows=rows, cols=cols)
        table.alignment = WD_TABLE_ALIGNMENT.LEFT
        table.autofit = False
        for row in table.rows:
            for i, w in enumerate(widths_in):
                row.cells[i].width = Inches(w)
        return table

    def header_cell(self, cell: _Cell, text: str, *, right: bool = False) -> None:
        p = cell.paragraphs[0]
        r = p.add_run(text)
        r.bold = True
        r.font.size = self.theme.small
        if right:
            p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        self.cell_rule(cell, bottom=True, size=8)

    def cell(self, cell: _Cell, text: str | None, *, right: bool = False, bold: bool = False) -> None:
        p = cell.paragraphs[0]
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.space_before = Pt(2)
        self.value_or_placeholder(p, text, bold=bold)
        if right:
            p.alignment = WD_ALIGN_PARAGRAPH.RIGHT

    def cell_rule(self, cell: _Cell, *, top: bool = False, bottom: bool = False, size: int = 4) -> None:
        tc_pr = cell._tc.get_or_add_tcPr()
        borders = tc_pr.find(qn("w:tcBorders"))
        if borders is None:
            borders = OxmlElement("w:tcBorders")
            tc_pr.append(borders)
        for edge, on in (("top", top), ("bottom", bottom)):
            if not on:
                continue
            el = OxmlElement(f"w:{edge}")
            el.set(qn("w:val"), "single")
            el.set(qn("w:sz"), str(size))
            el.set(qn("w:color"), self.theme.rule)
            borders.append(el)

    def row_rule(self, table: Table, row_idx: int, *, top: bool = False, bottom: bool = True, size: int = 4) -> None:
        for c in table.rows[row_idx].cells:
            self.cell_rule(c, top=top, bottom=bottom, size=size)

    # ---------- low-level ----------
    @staticmethod
    def _bottom_border(p: Paragraph, color: str, size: int = 8) -> None:
        p_pr = p._p.get_or_add_pPr()
        for old in p_pr.findall(qn("w:pBdr")):
            p_pr.remove(old)
        bdr = OxmlElement("w:pBdr")
        bottom = OxmlElement("w:bottom")
        bottom.set(qn("w:val"), "single")
        bottom.set(qn("w:sz"), str(size))
        bottom.set(qn("w:space"), "4")
        bottom.set(qn("w:color"), color)
        bdr.append(bottom)
        p_pr.append(bdr)

    @staticmethod
    def add_field(p: Paragraph, instr: str) -> None:
        """Insert a live Word field (PAGE, NUMPAGES) so 'Page X of Y' stays correct after edits."""
        for kind, text in (("begin", None), ("instr", instr), ("separate", None), ("text", "1"), ("end", None)):
            run = p.add_run()
            if kind == "instr":
                el = OxmlElement("w:instrText")
                el.set(qn("xml:space"), "preserve")
                el.text = f" {text} "
            elif kind == "text":
                run.text = text
                continue
            else:
                el = OxmlElement("w:fldChar")
                el.set(qn("w:fldCharType"), kind)
            run._r.append(el)
