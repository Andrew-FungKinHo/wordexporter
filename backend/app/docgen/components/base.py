"""IDocumentComponent: one self-contained section of a document."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Protocol

from docx.document import Document

from ...models import Project
from ..styler import WordDocumentStyler


@dataclass(frozen=True)
class Firm:
    name: str = "Northline Architects Inc."
    address: str = "120 King St W, Suite 800, Toronto ON"
    phone: str = "416-555-0142"


@dataclass
class RenderContext:
    doc: Document
    styler: WordDocumentStyler
    project: Project
    firm: Firm = field(default_factory=Firm)
    discipline: str = "Architectural Services"
    warnings: list[str] = field(default_factory=list)

    def warn(self, msg: str) -> None:
        self.warnings.append(msg)


class DocumentComponent(Protocol):
    name: str

    def render(self, ctx: RenderContext) -> None: ...
