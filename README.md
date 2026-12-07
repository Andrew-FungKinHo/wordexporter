# Word Exporter: demo rebuild

A rebuild of the **Fee Proposal Word Exporter** shown in `VIDEO-2025-09-25-10-42-57.mp4`. It goes from database records to a polished, branded Word document in about 150 ms. It was rebuilt on Tyce's stack: **React Router, TypeScript, Tiptap/ProseMirror, FastAPI, Pydantic, Python**.

```bash
./dev.sh                      # FastAPI on :8000, workspace on http://localhost:5173
cd backend && .venv/bin/python -m pytest -q   # 10 tests that open the generated .docx and assert on it
```

![flow](https://img.shields.io/badge/edit-autosave-blue) → ![flow](https://img.shields.io/badge/export-last%20saved%20record-blue) → ![flow](https://img.shields.io/badge/builder-components-blue) → ![flow](https://img.shields.io/badge/.docx-branded-blue)

## Architecture diagram

![High-level design](docs/architecture.svg)

Editable version: `docs/architecture.excalidraw`. Open it at excalidraw.com (File → Open) or in the VS Code Excalidraw extension. Regenerate it with `python3 docs/gen_architecture.py`.

## What it does

| Feature | Where |
|---|---|
| Rich-text scope editing (Tiptap). The ProseMirror JSON is stored as-is and rendered natively into Word: bullets, numbering, nesting, bold/italic/underline/highlight | `web/app/components/RichTextEditor.tsx`, `backend/app/docgen/prosemirror.py` |
| Autosave. Export always uses the **last saved** record, as in the original | `useAutosave` in `web/app/routes/project.tsx` |
| **Live Word preview** that renders the *actual* generated .docx in the browser (docx-preview), so the preview can't drift from the export | `web/app/components/DocxPreview.tsx` |
| Three document types from one builder framework: **Fee Proposal**, **ASA**, and **GC Bid Proposal** (new, assembled from existing components) | `backend/app/docgen/builders/` |
| Missing data never breaks the export. It renders a red `##` placeholder and a warning, and **each warning links back to the field** | `styler.value_or_placeholder`, `Warnings` in `project.tsx` |
| One broken component doesn't lose the whole document: it is isolated and replaced by a notice | `DocumentBuilder.build` |
| Totals are never printed wrong: if any input is missing, the total becomes `##` | `docgen/calc.py`, `web/app/lib/money.ts` |
| Brand fidelity: theme fonts and colours are stripped from the default template, bullets use real Unicode glyphs, Page X of Y uses live Word fields, the first page has a different header | `docgen/styler.py`, `components/page_setup.py` |

## Architecture: same shape as the original C# design

```
backend/app/
  models.py                     DocumentGenerationRequest, Project, Phase…   (was Models/DocumentGenerationRequest.cs)
  docgen/
    theme.py                    DocumentTheme: colours, fonts, sizes, spacing  (was Common/DocumentTheme.cs)
    styler.py                   WordDocumentStyler: all visual decisions       (was Common/WordDocumentStyler.cs)
    components/                 Reusable building blocks                      (was Builders/Components/*.cs)
      page_setup  header  scopes_list  fee_tables  consultant_table (+admin fee)
      contract_terms  signature  asa  estimate (new: CSI bid summary, alternates, exclusions)
    builders/                   A document type = ordered list of components    (was Builders/*DocumentBuilder.cs)
      fee_proposal  asa  bid_proposal
    service.py                  WordDocumentGenerationService                  (was Services/WordDocumentGenerationService.cs)
    prosemirror.py              NEW: editor JSON → native Word paragraphs
    calc.py                     NEW: pure Decimal money maths, unit-tested
```

Adding a document type means writing a new builder that lists components. See `bid_proposal.py`: about 20 lines, with no new rendering code apart from the estimate table.
