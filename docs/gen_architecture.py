"""Generate docs/architecture.excalidraw (+ architecture.svg preview) from one layout definition.

Run:  python3 docs/gen_architecture.py
Open the .excalidraw file at excalidraw.com (File → Open) or with the VS Code Excalidraw extension.
"""

from __future__ import annotations

import json
import random
from html import escape
from pathlib import Path

OUT = Path(__file__).parent
random.seed(7)

FONT = 2  # Helvetica
LINE_H = 1.25
PAD = 10

# zone palettes: (background, stroke)
BLUE = ("#e7f5ff", "#1971c2")
ORANGE = ("#fff4e6", "#e8590c")
GREEN = ("#ebfbee", "#2f9e44")
VIOLET = ("#f3f0ff", "#6741d9")
GREY = ("#f8f9fa", "#495057")
WHITE = "#ffffff"
DASH = 'stroke-dasharray="8 6"'

elements: list[dict] = []
svg: list[str] = []
_ids = 0


def _id(prefix: str) -> str:
    global _ids
    _ids += 1
    return f"{prefix}-{_ids}"


def _base(kind: str, x: float, y: float, w: float, h: float, stroke: str, bg: str = "transparent", **kw) -> dict:
    return {
        "id": kw.pop("id", None) or _id(kind), "type": kind, "x": x, "y": y, "width": w, "height": h,
        "angle": 0, "strokeColor": stroke, "backgroundColor": bg, "fillStyle": "solid",
        "strokeWidth": kw.pop("strokeWidth", 2), "strokeStyle": kw.pop("strokeStyle", "solid"),
        "roughness": 1, "opacity": 100, "groupIds": [], "frameId": None,
        "roundness": kw.pop("roundness", {"type": 3}), "seed": random.randint(1, 2**31),
        "version": 1, "versionNonce": random.randint(1, 2**31), "isDeleted": False,
        "boundElements": [], "updated": 1765130000000, "link": None, "locked": False, **kw,
    }


def _fit_font(text: str, w: float, h: float, max_size: float) -> float:
    lines = text.split("\n")
    longest = max(len(line) for line in lines)
    by_w = (w - 2 * PAD) / (longest * 0.56)
    by_h = (h - 2 * PAD) / (len(lines) * LINE_H)
    return round(min(max_size, by_w, by_h), 1)


def _text(x, y, w, h, text, size, color, align="left", container=None) -> dict:
    t = _base("text", x, y, w, h, color, roundness=None, strokeWidth=1)
    t.update({
        "text": text, "originalText": text, "fontSize": size, "fontFamily": FONT,
        "textAlign": align, "verticalAlign": "top" if container else "top",
        "containerId": container, "autoResize": True, "lineHeight": LINE_H,
    })
    return t


def _svg_text(x, y, text, size, color, anchor="start"):
    for i, line in enumerate(text.split("\n")):
        svg.append(
            f'<text x="{x}" y="{y + size + i * size * LINE_H}" font-size="{size}" fill="{color}" '
            f'font-family="Helvetica, Arial, sans-serif" text-anchor="{anchor}" xml:space="preserve">{escape(line)}</text>'
        )


def box(x, y, w, h, text, palette, *, max_font=16, dashed=False, align="left", bg=None) -> dict:
    fill, stroke = palette
    bg = bg or fill
    r = _base("rectangle", x, y, w, h, stroke, bg, strokeStyle="dashed" if dashed else "solid")
    size = _fit_font(text, w, h, max_font)
    th = len(text.split("\n")) * size * LINE_H
    tx = x + PAD
    t = _text(tx, y + PAD, w - 2 * PAD, th, text, size, "#1e1e1e", align=align, container=r["id"])
    if align == "center":
        t["verticalAlign"] = "middle"
        t["y"] = y + (h - th) / 2
    r["boundElements"].append({"type": "text", "id": t["id"]})
    elements.extend([r, t])
    svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{bg}" stroke="{stroke}" '
               f'stroke-width="2" {DASH if dashed else ""}/>')
    if align == "center":
        _svg_text(x + w / 2, t["y"], text, size, "#1e1e1e", "middle")
    else:
        _svg_text(tx, y + PAD, text, size, "#1e1e1e")
    return r


def zone(x, y, w, h, label, palette) -> dict:
    fill, stroke = palette
    r = _base("rectangle", x, y, w, h, stroke, fill, strokeStyle="dashed", strokeWidth=2)
    r["opacity"] = 60
    elements.append(r)
    svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="{fill}" fill-opacity="0.6" '
               f'stroke="{stroke}" stroke-width="2" stroke-dasharray="10 8"/>')
    label_text(x + 20, y + 14, label, 20, stroke)
    return r


def label_text(x, y, text, size, color="#1e1e1e"):
    lines = text.split("\n")
    w = max(len(line) for line in lines) * size * 0.56
    elements.append(_text(x, y, w, len(lines) * size * LINE_H, text, size, color))
    _svg_text(x, y, text, size, color)


def arrow(a: dict, b: dict, pts: list[tuple[float, float]], label: str | None = None, *,
          color="#495057", dashed=False, label_seg: int | None = None) -> None:
    """pts are absolute coordinates; first/last should sit on the edges of a and b."""
    x0, y0 = pts[0]
    rel = [[px - x0, py - y0] for px, py in pts]
    xs, ys = [p[0] for p in rel], [p[1] for p in rel]
    ar = _base("arrow", x0, y0, max(xs) - min(xs), max(ys) - min(ys), color,
               strokeStyle="dashed" if dashed else "solid", roundness={"type": 2})
    ar.update({
        "points": rel, "lastCommittedPoint": None, "startArrowhead": None, "endArrowhead": "arrow",
        "startBinding": {"elementId": a["id"], "focus": 0, "gap": 4},
        "endBinding": {"elementId": b["id"], "focus": 0, "gap": 4}, "elbowed": False,
    })
    a["boundElements"].append({"type": "arrow", "id": ar["id"]})
    b["boundElements"].append({"type": "arrow", "id": ar["id"]})
    elements.append(ar)
    d = " ".join(f"{'M' if i == 0 else 'L'}{px},{py}" for i, (px, py) in enumerate(pts))
    svg.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="2" marker-end="url(#ah)" '
               f'{DASH if dashed else ""}/>')
    if label:
        size = 14
        i = label_seg if label_seg is not None else len(pts) // 2
        (ax, ay), (bx, by) = pts[i - 1], pts[i]
        mx, my = (ax + bx) / 2, (ay + by) / 2
        lines = label.split("\n")
        lw, lh = max(len(line) for line in lines) * size * 0.56, len(lines) * size * LINE_H
        t = _text(mx - lw / 2, my - lh / 2, lw, lh, label, size, color, align="center", container=ar["id"])
        t["verticalAlign"] = "middle"
        ar["boundElements"].append({"type": "text", "id": t["id"]})
        elements.append(t)
        svg.append(f'<rect x="{mx - lw / 2 - 4}" y="{my - lh / 2 - 2}" width="{lw + 8}" height="{lh + 4}" fill="#ffffff"/>')
        _svg_text(mx, my - lh / 2, label, size, color, "middle")


# ───────────────────────────── layout ─────────────────────────────
label_text(40, 20, "Word Exporter — High-Level Design", 36)
label_text(40, 72, "Edit in a Tiptap workspace → autosave → FastAPI → component-based python-docx builders → "
                   "branded .docx (live preview + download)", 16, "#495057")

# Zone A — Browser
zone(40, 130, 620, 900, "BROWSER · web/ — React Router SPA · TS · Tailwind", BLUE)
routes = box(70, 190, 560, 240,
             "routes/   (app/routes.ts → layout + index + projects/:projectId)\n\n"
             "root.tsx — Layout · HydrateFallback · ErrorBoundary\n"
             "workspace.tsx — sidebar · clientLoader → listProjects()\n"
             "home.tsx — redirect to first project\n"
             "project.tsx — Editor\n"
             "   • project state + useAutosave (debounce 600 ms)\n"
             "   • live preview after each save · Export to Word\n"
             "   • Warnings → scroll/focus the source field", (WHITE, BLUE[1]))
comps = box(70, 460, 270, 230,
            "components/\n\nRichTextEditor.tsx\n  Tiptap StarterKit + Highlight\n  emits ProseMirror JSON\n"
            "DocxPreview.tsx\n  docx-preview renders the\n  real generated .docx\nfields.tsx\n  TextField · MoneyField · Section",
            (WHITE, BLUE[1]))
lib = box(360, 460, 270, 230,
          "lib/\n\napi.ts — fetch client\n  getProject · saveProject\n  generateDocument · download\n"
          "types.ts — mirrors Pydantic\n  models (PMDoc = JSONContent)\nmoney.ts — totals & format\n  same rules as calc.py",
          (WHITE, BLUE[1]))
vite = box(70, 720, 560, 70, "vite.config.ts — dev proxy   /api  →  http://127.0.0.1:8000", (WHITE, BLUE[1]),
           align="center", max_font=16)
user = box(70, 830, 560, 80, "👷  Proposal coordinator / Estimator\nedits scopes, fees, estimate → clicks Export to Word",
           GREY, align="center", max_font=16)
arrow(routes, comps, [(205, 430), (205, 460)], color=BLUE[1])
arrow(routes, lib, [(495, 430), (495, 460)], color=BLUE[1])

# Zone B — API
zone(720, 130, 520, 900, "API · backend/app — FastAPI · Pydantic v2", ORANGE)
main = box(750, 190, 460, 240,
           "main.py — FastAPI app + CORS\n\n"
           "GET   /api/projects\n"
           "GET   /api/projects/{id}\n"
           "PUT   /api/projects/{id}        (autosave)\n"
           "POST  /api/documents            → .docx\n"
           "         Content-Disposition · X-Document-Warnings\n"
           "POST  /api/reset", (WHITE, ORANGE[1]))
db = box(750, 470, 220, 210,
         "DB  dict[str, Project]\n(in-memory)\n\nseed.py — fictional data\n• Harbourview (architect)\n"
         "• Riverside (GC bid)\n\nprod → PostgreSQL", (WHITE, ORANGE[1]))
models = box(990, 470, 220, 210,
             "models.py  (Pydantic)\n\nProject · Phase · Party\nConsultant · CostLine\nEstimate · Markups\n"
             "AdditionalService\nDocumentType (enum)\nDocumentGenerationRequest\nMoney = Decimal → JSON number",
             (WHITE, ORANGE[1]))
tests = box(750, 720, 460, 120,
            "tests/test_docgen.py — pytest (10 tests)\n\nTestClient → API → open the .docx with python-docx\n"
            "assert text · totals · warnings · styles · fonts/bullets\nerror isolation · last-saved semantics",
            GREY)
arrow(main, db, [(860, 430), (860, 470)], "load / save", color=ORANGE[1])
arrow(main, models, [(1100, 430), (1100, 470)], color=ORANGE[1])

# Zone C — Doc generation
zone(1300, 130, 1060, 900, "DOC GENERATION · backend/app/docgen — python-docx", GREEN)
service = box(1330, 190, 440, 110,
              "service.py — WordDocumentGenerationService\n\ngenerate(request) → BuildResult\n"
              "BUILDERS: DocumentType → Builder class", (WHITE, GREEN[1]))
builders = box(1330, 340, 440, 260,
               "builders/   (a document = ordered list of components)\n\n"
               "base.py — DocumentBuilder.build()\n"
               "  new Document → RenderContext\n"
               "  for c in components: try render\n"
               "     except → red notice + warning (isolation)\n"
               "  → BuildResult(bytes, filename, warnings)\n\n"
               "fee_proposal.py — FeeProposalDocumentBuilder\n"
               "asa.py — AsaDocumentBuilder\n"
               "bid_proposal.py — BidProposalDocumentBuilder", (WHITE, GREEN[1]))
components = box(1810, 190, 520, 410,
                 "components/   (DocumentComponent: name + render(ctx))\n\n"
                 "base.py — RenderContext(doc, styler, project, firm, warnings)\n"
                 "page_setup.py — Letter, margins, header PAGE/NUMPAGES\n"
                 "header.py — letterhead, title, project info table\n"
                 "scopes_list.py — included phases → prosemirror\n"
                 "fee_tables.py — fixed fees, '32 @ $1,000', TOTAL\n"
                 "consultant_table.py — consultants + 5% admin fee\n"
                 "contract_terms.py — numbered terms\n"
                 "signature.py — firm + client sign-off (PO opt.)\n"
                 "asa.py — ASA description + fee table\n"
                 "estimate.py — CSI summary, markups, alternates,\n"
                 "                     exclusions", (WHITE, GREEN[1]))
styler = box(1330, 640, 330, 200,
             "styler.py — WordDocumentStyler\n\nbase styles · strip theme fonts/colours\n"
             "Unicode bullets · headings · tables\ncell rules · live Word fields\n"
             "value_or_placeholder → red '##'\nmoney() → $1,234 / ($12,800)", (WHITE, GREEN[1]))
theme = box(1690, 640, 190, 200,
            "theme.py\nDocumentTheme\n\n#3559FF · Arial\n14/12/11/10 pt\nspacing 2.0 / 1.0\nmissing = '##'",
            (WHITE, GREEN[1]))
pm = box(1910, 640, 200, 200,
         "prosemirror.py\n\nTiptap JSON → Word\nparagraph · heading\nbullet / ordered (nested)\n"
         "bold · italic · underline\nstrike · highlight\nunknown → text + warning",
         (WHITE, GREEN[1]))
calc = box(2140, 640, 190, 200,
           "calc.py\n\nDecimal money maths\nphases_total\nconsultants_total\nadmin_fee\nsummarize_estimate\n"
           "None if input missing", (WHITE, GREEN[1]))
output = box(1330, 880, 1000, 70,
             "python-docx Document.save()  →  .docx bytes  +  warnings[]  →  HTTP response",
             (WHITE, GREEN[1]), align="center")

arrow(service, builders, [(1550, 300), (1550, 340)], "pick builder", color=GREEN[1])
arrow(builders, components, [(1770, 470), (1810, 470)], color=GREEN[1])
arrow(components, styler, [(1860, 600), (1600, 640)], color=GREEN[1])
arrow(components, pm, [(2010, 600), (2010, 640)], color=GREEN[1])
arrow(components, calc, [(2235, 600), (2235, 640)], color=GREEN[1])
arrow(styler, theme, [(1660, 740), (1690, 740)], color=GREEN[1])
arrow(builders, output, [(1350, 600), (1350, 615), (1310, 615), (1310, 915), (1330, 915)], color=GREEN[1])

# Cross-zone arrows
arrow(lib, main, [(630, 560), (690, 560), (690, 300), (750, 300)], "HTTP JSON /api\n(Vite proxy)", color="#1e1e1e")
arrow(main, service, [(1210, 245), (1330, 245)], "POST\n/documents", color="#1e1e1e")
arrow(service, db, [(1440, 300), (1440, 320), (1285, 320), (1285, 450), (930, 450), (930, 470)],
      "load LAST SAVED project", color="#1e1e1e", label_seg=4)
arrow(output, main, [(1830, 950), (1830, 1000), (1260, 1000), (1260, 400), (1210, 400)],
      ".docx + warnings", color="#1e1e1e", label_seg=2)
arrow(models, lib, [(1100, 680), (1100, 700), (1225, 700), (1225, 1010), (645, 1010), (645, 650), (630, 650)],
      "shared contract (types.ts mirrors models.py; prod: OpenAPI → generated TS client)", color=VIOLET[1],
      dashed=True, label_seg=4)

# Data-flow band
zone(40, 1080, 2320, 250, "REQUEST FLOW · Export to Word", VIOLET)
steps = [
    "1  User edits scope\nin Tiptap / fee fields",
    "2  useAutosave\ndebounce 600 ms →\nPUT /api/projects/{id}",
    "3  Saved → version++ →\nPOST /api/documents\n{project_id, document_type}",
    "4  Service loads the\nLAST SAVED Project\n(deep copy)",
    "5  Builder runs its\ncomponents in order\n(each isolated)",
    "6  Styler + Theme brand it;\nprosemirror + calc\nfill the content",
    "7  Response: .docx +\nX-Document-Warnings",
    "8  docx-preview renders ·\nExport downloads ·\nwarnings link to fields",
]
sw, gap, sx = 255, 32, 60
prev = None
for i, s in enumerate(steps):
    b = box(sx + i * (sw + gap), 1140, sw, 160, s, (WHITE, VIOLET[1]), align="center", max_font=17)
    if prev:
        x = sx + i * (sw + gap)
        arrow(prev, b, [(x - gap, 1220), (x, 1220)], color=VIOLET[1])
    prev = b

# Legend
label_text(40, 1350, "Legend:  solid arrow = call / data flow   ·   dashed violet = shared type contract   ·   "
                     "dashed zones = deployable units   ·   grey = actor / tests", 14, "#495057")

# ───────────────────────────── write ─────────────────────────────
doc = {"type": "excalidraw", "version": 2, "source": "https://excalidraw.com", "elements": elements,
       "appState": {"viewBackgroundColor": "#ffffff", "gridSize": None}, "files": {}}
(OUT / "architecture.excalidraw").write_text(json.dumps(doc, indent=1, ensure_ascii=False))

W, H = 2400, 1390
(OUT / "architecture.svg").write_text(
    f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
    '<defs><marker id="ah" markerWidth="10" markerHeight="8" refX="9" refY="4" orient="auto">'
    '<path d="M0,0 L10,4 L0,8 z" fill="#495057"/></marker></defs>'
    f'<rect width="{W}" height="{H}" fill="#ffffff"/>' + "".join(svg) + "</svg>"
)
print(f"wrote {len(elements)} elements")
