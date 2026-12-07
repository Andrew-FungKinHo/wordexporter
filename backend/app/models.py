"""Domain models. Pydantic is the contract between the editor (TS) and the exporter (Python)."""

from __future__ import annotations

import datetime as dt
from decimal import Decimal
from enum import Enum
from typing import Annotated, Any

from pydantic import BaseModel, Field, PlainSerializer

# Money stays exact (Decimal) inside Python, serialises as a JSON number for the UI.
Money = Annotated[Decimal, PlainSerializer(lambda v: float(v), return_type=float, when_used="json")]

# Rich text is stored exactly as the Tiptap / ProseMirror editor emits it.
ProseMirrorDoc = dict[str, Any]


class Party(BaseModel):
    name: str | None = None
    contact: str | None = None
    address: str | None = None


class Phase(BaseModel):
    """One scope phase, e.g. 'Site Plan Approval'. Scope text + its fixed fee."""

    id: str
    name: str
    scope: ProseMirrorDoc = Field(default_factory=lambda: {"type": "doc", "content": []})
    fee: Money | None = None
    # Unit-priced phases ("32 @ $1,000") instead of a lump sum.
    quantity: int | None = None
    unit_rate: Money | None = None
    included: bool = True

    @property
    def total(self) -> Decimal | None:
        if self.quantity is not None and self.unit_rate is not None:
            return self.unit_rate * self.quantity
        return self.fee


class Consultant(BaseModel):
    discipline: str
    firm: str | None = None
    fee: Money | None = None


class CostLine(BaseModel):
    """Estimate line, grouped by CSI MasterFormat division (GC bid proposals)."""

    division: str  # e.g. "03"
    description: str
    cost: Money | None = None


class Markups(BaseModel):
    general_conditions_pct: Decimal = Decimal("8")
    overhead_profit_pct: Decimal = Decimal("5")
    contingency_pct: Decimal = Decimal("3")
    bond_pct: Decimal = Decimal("1")


class Estimate(BaseModel):
    lines: list[CostLine] = []
    markups: Markups = Markups()
    exclusions: list[str] = []
    alternates: list[CostLine] = []


class AdditionalService(BaseModel):
    """ASA = Additional Services Authorization (change in scope after the proposal is signed)."""

    number: str | None = None
    description: ProseMirrorDoc = Field(default_factory=lambda: {"type": "doc", "content": []})
    items: list[Consultant] = []  # reuse: title + fee


class Project(BaseModel):
    id: str
    name: str
    number: str | None = None
    address: str | None = None
    date: dt.date | None = None
    description: str | None = None
    client: Party = Party()
    prepared_by: Party = Party()
    phases: list[Phase] = []
    consultants: list[Consultant] = []
    admin_fee_pct: Decimal | None = Decimal("5")  # None = not applied -> table skipped
    terms: list[str] = []
    asa: AdditionalService | None = None
    estimate: Estimate | None = None
    updated_at: str | None = None


class DocumentType(str, Enum):
    fee_proposal = "fee_proposal"
    asa = "asa"
    bid_proposal = "bid_proposal"


class DocumentGenerationRequest(BaseModel):
    project_id: str
    document_type: DocumentType
