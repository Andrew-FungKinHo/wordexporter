"""Render Tiptap / ProseMirror JSON into native Word paragraphs.

The editor's document model is the source of truth; Word is one *projection* of it.
Unknown nodes degrade to their plain text instead of failing the export.
"""

from __future__ import annotations

from typing import Any

from docx.document import Document
from docx.enum.text import WD_COLOR_INDEX
from docx.text.paragraph import Paragraph

Node = dict[str, Any]

_LIST_STYLES = {
    ("bulletList", 1): "List Bullet",
    ("bulletList", 2): "List Bullet 2",
    ("orderedList", 1): "List Number",
    ("orderedList", 2): "List Number 2",
}


def plain_text(node: Node) -> str:
    if node.get("type") == "text":
        return node.get("text", "")
    return "".join(plain_text(c) for c in node.get("content", []))


def is_empty(doc: Node | None) -> bool:
    return not doc or not plain_text(doc).strip()


def render(doc: Document, pm: Node, *, heading_offset: int = 1, warnings: list[str] | None = None) -> None:
    for node in pm.get("content", []):
        _block(doc, node, depth=0, heading_offset=heading_offset, warnings=warnings)


def _block(doc: Document, node: Node, depth: int, heading_offset: int, warnings: list[str] | None) -> None:
    kind = node.get("type")
    if kind == "paragraph":
        _inline(doc.add_paragraph(), node)
    elif kind == "heading":
        level = min(node.get("attrs", {}).get("level", 1) + heading_offset, 3)
        _inline(doc.add_paragraph(style=f"Heading {level}"), node)
    elif kind in ("bulletList", "orderedList"):
        for item in node.get("content", []):
            _list_item(doc, item, kind, depth + 1, heading_offset, warnings)
    elif kind == "blockquote":
        for child in node.get("content", []):
            p = doc.add_paragraph(style="Quote")
            _inline(p, child)
    elif kind == "horizontalRule":
        doc.add_paragraph("―" * 20)
    else:
        if warnings is not None:
            warnings.append(f"Unsupported editor block '{kind}' exported as plain text")
        text = plain_text(node)
        if text:
            doc.add_paragraph(text)


def _list_item(doc: Document, item: Node, list_kind: str, depth: int, heading_offset: int, warnings) -> None:
    style = _LIST_STYLES.get((list_kind, min(depth, 2)), "List Bullet")
    first = True
    for child in item.get("content", []):
        if child.get("type") == "paragraph" and first:
            _inline(doc.add_paragraph(style=style), child)
            first = False
        elif child.get("type") in ("bulletList", "orderedList"):
            for sub in child.get("content", []):
                _list_item(doc, sub, child["type"], depth + 1, heading_offset, warnings)
        else:
            _block(doc, child, depth, heading_offset, warnings)


def _inline(p: Paragraph, node: Node) -> None:
    for child in node.get("content", []):
        kind = child.get("type")
        if kind == "hardBreak":
            p.add_run().add_break()
            continue
        if kind != "text":
            continue
        run = p.add_run(child.get("text", ""))
        for mark in child.get("marks", []):
            m = mark.get("type")
            if m == "bold":
                run.bold = True
            elif m == "italic":
                run.italic = True
            elif m == "underline":
                run.underline = True
            elif m == "strike":
                run.font.strike = True
            elif m == "highlight":
                run.font.highlight_color = WD_COLOR_INDEX.YELLOW
