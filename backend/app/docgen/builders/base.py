"""IDocumentBuilder: a document type is just an ordered list of components.

Adding a new document type = a new builder listing existing components. No rendering code changes.
"""

from __future__ import annotations

import io
from dataclasses import dataclass, field

from docx import Document

from ...models import Project
from ..components import Firm, RenderContext
from ..components.base import DocumentComponent
from ..styler import WordDocumentStyler
from ..theme import DEFAULT_THEME, DocumentTheme


@dataclass
class BuildResult:
    content: bytes
    filename: str
    warnings: list[str] = field(default_factory=list)


class DocumentBuilder:
    title: str = "Document"
    file_prefix: str = "Document"
    discipline: str = "Architectural Services"
    firm: Firm = Firm()

    def components(self) -> list[DocumentComponent]:
        raise NotImplementedError

    def build(self, project: Project, *, theme: DocumentTheme = DEFAULT_THEME, firm: Firm | None = None) -> BuildResult:
        doc = Document()
        ctx = RenderContext(doc=doc, styler=WordDocumentStyler(doc, theme), project=project,
                            firm=firm or self.firm, discipline=self.discipline)
        for component in self.components():
            # Error isolation: one broken section must never cost the user the whole document.
            try:
                component.render(ctx)
            except Exception as exc:  # noqa: BLE001 - deliberate boundary
                ctx.styler.placeholder_notice(f"{component.name} could not be generated")
                ctx.warn(f"{component.name} failed: {exc}")
        buf = io.BytesIO()
        doc.save(buf)
        safe = "".join(ch if ch.isalnum() else "_" for ch in (project.number or project.id))
        return BuildResult(buf.getvalue(), f"{self.file_prefix}_{safe}.docx", ctx.warnings)
