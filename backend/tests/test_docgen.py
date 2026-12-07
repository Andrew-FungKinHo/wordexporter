import io
import json
from decimal import Decimal
from urllib.parse import unquote

import pytest
from docx import Document
from fastapi.testclient import TestClient

from app.docgen.builders import FeeProposalDocumentBuilder
from app.docgen.builders.base import DocumentBuilder
from app.docgen.calc import summarize_estimate
from app.docgen.components import HeaderComponent
from app.main import app
from app.seed import projects

client = TestClient(app)


@pytest.fixture(autouse=True)
def _reset():
    client.post("/api/reset")


def all_text(content: bytes) -> str:
    doc = Document(io.BytesIO(content))
    parts = [p.text for p in doc.paragraphs]
    for t in doc.tables:
        for row in t.rows:
            parts.extend(c.text for c in row.cells)
    return "\n".join(parts)


def export(project_id: str, kind: str):
    r = client.post("/api/documents", json={"project_id": project_id, "document_type": kind})
    assert r.status_code == 200
    return r, all_text(r.content), json.loads(unquote(r.headers["x-document-warnings"]))


def test_fee_proposal_has_scopes_fees_and_total():
    r, text, warnings = export("harbourview", "fee_proposal")
    assert "FeeProposal_26_118P01.docx" in r.headers["content-disposition"]
    assert "SCOPE OF WORK – ARCHITECTURAL SERVICES" in text
    assert "Preparation of documents for minor variance submission." in text
    assert "32 @ $1,000" in text
    assert "$880,000" in text  # 848k lump sums + 32 site visits @ $1k
    assert "$12,600" in text  # 5% admin on $252k consultants
    assert warnings == []


def test_export_uses_last_saved_data():
    p = client.get("/api/projects/harbourview").json()
    p["phases"][0]["fee"] = 40000
    client.put("/api/projects/harbourview", json=p)
    _, text, _ = export("harbourview", "fee_proposal")
    assert "$40,000" in text and "$885,000" in text


def test_missing_data_renders_placeholder_and_warns_instead_of_failing():
    p = client.get("/api/projects/harbourview").json()
    p["phases"][1]["fee"] = None
    p["phases"][2]["scope"] = {"type": "doc", "content": []}
    p["client"]["name"] = None
    client.put("/api/projects/harbourview", json=p)
    _, text, warnings = export("harbourview", "fee_proposal")
    assert "##" in text
    assert "Missing fee: Site Plan Approval" in warnings
    assert "Empty scope: Design Development" in warnings
    assert "$880,000" not in text  # never print a wrong total


def test_admin_fee_table_skipped_when_not_applied():
    p = client.get("/api/projects/harbourview").json()
    p["admin_fee_pct"] = None
    client.put("/api/projects/harbourview", json=p)
    _, text, warnings = export("harbourview", "fee_proposal")
    assert "Administration Fee" not in text and warnings == []


def test_asa_and_bid_documents():
    _, asa, _ = export("harbourview", "asa")
    assert "ASA-004" in asa and "$24,500" in asa
    _, bid, warnings = export("riverside", "bid_proposal")
    assert "TOTAL BID PRICE" in bid and "$3,255,618.64" in bid and "($12,800)" in bid
    assert "Ridgeway Builders Ltd." in bid and "Concrete" in bid and "Hazardous material abatement." in bid
    assert warnings == []


def test_document_type_without_data_still_generates():
    _, text, warnings = export("riverside", "asa")
    assert "No additional services recorded" in text
    assert warnings == ["Project has no ASA data"]


def test_estimate_markups_compound_correctly():
    s = summarize_estimate(projects()["riverside"].estimate)
    assert s.subtotal == Decimal("2759700")
    assert s.general_conditions == Decimal("220776.00")
    assert s.total == s.subtotal + s.general_conditions + s.overhead_profit + s.contingency + s.bond


def test_rich_text_marks_and_nested_lists_survive():
    p = projects()["harbourview"]
    p.phases[0].scope = {"type": "doc", "content": [
        {"type": "paragraph", "content": [
            {"type": "text", "text": "Bold ", "marks": [{"type": "bold"}]},
            {"type": "text", "text": "italic", "marks": [{"type": "italic"}]}]},
        {"type": "bulletList", "content": [{"type": "listItem", "content": [
            {"type": "paragraph", "content": [{"type": "text", "text": "Parent"}]},
            {"type": "bulletList", "content": [{"type": "listItem", "content": [
                {"type": "paragraph", "content": [{"type": "text", "text": "Child"}]}]}]}]}]},
        {"type": "mysteryWidget", "content": [{"type": "text", "text": "fallback text"}]},
    ]}
    result = FeeProposalDocumentBuilder().build(p)
    doc = Document(io.BytesIO(result.content))
    runs = {r.text: r for para in doc.paragraphs for r in para.runs}
    assert runs["Bold "].bold and runs["italic"].italic
    styles = {para.text: para.style.name for para in doc.paragraphs}
    assert styles["Parent"] == "List Bullet" and styles["Child"] == "List Bullet 2"
    assert "fallback text" in styles
    assert any("mysteryWidget" in w for w in result.warnings)


def test_one_broken_component_does_not_kill_the_document():
    class Boom:
        name = "Exploding section"

        def render(self, ctx):
            raise ValueError("bad data")

    class Builder(DocumentBuilder):
        def components(self):
            return [HeaderComponent("Test"), Boom()]

    result = Builder().build(projects()["harbourview"])
    assert "Exploding section could not be generated" in all_text(result.content)
    assert result.warnings == ["Exploding section failed: bad data"]


def test_brand_font_everywhere_and_portable_bullets():
    """Regression: default template leaked Cambria (theme fonts) and Symbol-font bullets ('□' in previews)."""
    import zipfile

    result = FeeProposalDocumentBuilder().build(projects()["harbourview"])
    z = zipfile.ZipFile(io.BytesIO(result.content))
    styles, numbering = z.read("word/styles.xml").decode(), z.read("word/numbering.xml").decode()
    assert "asciiTheme" not in styles and "themeColor" not in styles
    assert "" not in numbering and 'w:val="•"' in numbering
