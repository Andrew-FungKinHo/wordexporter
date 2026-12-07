"""DocumentTheme: the single source of truth for brand. Mirrors DocumentTheme.cs from the original."""

from dataclasses import dataclass

from docx.shared import Pt, RGBColor


@dataclass(frozen=True)
class DocumentTheme:
    # Colours
    primary: RGBColor = RGBColor(0x35, 0x59, 0xFF)  # #3559FF
    text: RGBColor = RGBColor(0x00, 0x00, 0x00)
    muted: RGBColor = RGBColor(0x6B, 0x72, 0x80)
    placeholder: RGBColor = RGBColor(0xD0, 0x1C, 0x2B)  # red "##" for missing data
    rule: str = "9CA3AF"  # table rule colour (hex, used in raw OOXML)

    # Fonts
    font: str = "Arial"

    # Sizes (points)
    main_title: Pt = Pt(14)
    heading1: Pt = Pt(12)
    heading2: Pt = Pt(11)
    heading3: Pt = Pt(10)
    body: Pt = Pt(10)
    small: Pt = Pt(8)

    # Line spacing
    heading_line_spacing: float = 2.0
    body_line_spacing: float = 1.0

    # Placeholder shown wherever data is missing, so the doc still generates.
    missing: str = "##"


DEFAULT_THEME = DocumentTheme()
