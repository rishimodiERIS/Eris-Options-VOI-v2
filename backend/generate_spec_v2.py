"""
Generate Eris_Options_Tab_Product_Spec_v2.0.docx from the latest PRODUCT_SPEC.md content.
Run: python backend/generate_spec_v2.py
"""
from docx import Document
from docx.shared import Pt, RGBColor, Inches, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_ALIGN_VERTICAL
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from pathlib import Path

OUT = Path(__file__).parent.parent / "memory" / "Eris_Options_Tab_Product_Spec_v2.0.docx"

NAVY = RGBColor(0x1E, 0x3A, 0x8A)
BLUE = RGBColor(0x2B, 0x6C, 0xB0)
AMBER = RGBColor(0xB4, 0x53, 0x09)
GREY = RGBColor(0x47, 0x55, 0x69)
BLACK = RGBColor(0x0F, 0x17, 0x2A)
GREEN = RGBColor(0x16, 0x65, 0x34)

def shade(cell, hex_color):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), hex_color)
    tcPr.append(shd)

def style_run(run, *, size=11, bold=False, color=BLACK, mono=False):
    run.font.name = 'Consolas' if mono else 'Calibri'
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color

def add_heading(doc, text, level, color=NAVY):
    p = doc.add_paragraph()
    sizes = {0: 28, 1: 20, 2: 16, 3: 13}
    r = p.add_run(text)
    style_run(r, size=sizes[level], bold=True, color=color)
    p.paragraph_format.space_before = Pt(12 if level else 6)
    p.paragraph_format.space_after = Pt(6)
    return p

def add_para(doc, text, *, size=11, bold=False, italic=False, color=BLACK, mono=False):
    p = doc.add_paragraph()
    r = p.add_run(text)
    style_run(r, size=size, bold=bold, color=color, mono=mono)
    r.italic = italic
    p.paragraph_format.space_after = Pt(4)
    return p

def add_code_block(doc, text):
    p = doc.add_paragraph()
    r = p.add_run(text)
    style_run(r, size=9, mono=True, color=GREY)
    p.paragraph_format.left_indent = Inches(0.2)
    p.paragraph_format.space_after = Pt(6)
    # Light grey background via paragraph shading
    pPr = p._p.get_or_add_pPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear'); shd.set(qn('w:color'), 'auto'); shd.set(qn('w:fill'), 'F1F5F9')
    pPr.append(shd)
    return p

def add_bullet(doc, text, *, bold_prefix=None):
    p = doc.add_paragraph(style='List Bullet')
    if bold_prefix:
        r1 = p.add_run(bold_prefix)
        style_run(r1, size=10, bold=True, color=NAVY)
    r = p.add_run(text)
    style_run(r, size=10, color=BLACK)
    p.paragraph_format.space_after = Pt(2)
    return p

def add_table(doc, headers, rows, header_fill='1E3A8A', first_col_bold=True):
    t = doc.add_table(rows=1 + len(rows), cols=len(headers))
    t.style = 'Light Grid Accent 1'
    # Header
    for i, h in enumerate(headers):
        c = t.rows[0].cells[i]
        shade(c, header_fill)
        c.text = ''
        p = c.paragraphs[0]
        r = p.add_run(h)
        style_run(r, size=10, bold=True, color=RGBColor(0xFF, 0xFF, 0xFF))
        c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    # Body
    for ri, row in enumerate(rows, start=1):
        for ci, val in enumerate(row):
            c = t.rows[ri].cells[ci]
            c.text = ''
            p = c.paragraphs[0]
            r = p.add_run(str(val))
            bold = first_col_bold and ci == 0
            mono = ci > 0 and any(ch in str(val) for ch in ['{', '/', '#'])
            style_run(r, size=9, bold=bold, color=BLACK, mono=mono)
    return t

# ── Build document ──────────────────────────────────────────────────────
doc = Document()
for section in doc.sections:
    section.left_margin = Cm(2); section.right_margin = Cm(2)
    section.top_margin = Cm(2); section.bottom_margin = Cm(2)

# Title block
p = doc.add_paragraph()
r = p.add_run("Eris SOFR Futures — VOI + Options Tab")
style_run(r, size=26, bold=True, color=NAVY)
p.alignment = WD_ALIGN_PARAGRAPH.LEFT

p = doc.add_paragraph()
r = p.add_run("Product Specification v2.0")
style_run(r, size=16, bold=True, color=AMBER)

p = doc.add_paragraph()
r = p.add_run("Apr 20, 2026  •  Generated from /app/PRODUCT_SPEC.md")
style_run(r, size=10, color=GREY)
r.italic = True

doc.add_paragraph()

# 1. Overview
add_heading(doc, "1. Overview", 1)
add_para(doc,
    "A production-grade replica of erisfutures.com/volumeopeninterest extended with a fully-featured "
    "Options tab covering 2Y, 5Y, and 10Y Eris SOFR Swap Futures options. Futures and Spreads tabs "
    "pull live data from the Eris public site (with mock fallback). The Options tab is powered by an "
    "in-memory Black-76 pricing engine anchored to live futures settlement prices."
)
add_para(doc, "Live preview (fork): https://sofr-options-preview.preview.emergentagent.com",
         size=10, italic=True, color=GREY)

# 2. Architecture
add_heading(doc, "2. Architecture", 1)
add_code_block(doc,
"""/app
├── backend/
│   ├── server.py               # FastAPI routes, scraper, Black-76 engine, mock generators
│   ├── generate_spec_doc.py    # python-docx template for the downloadable .docx spec
│   ├── requirements.txt
│   └── .env                    # MONGO_URL, DB_NAME, CORS_ORIGINS
│
├── frontend/
│   ├── src/
│   │   ├── App.css             # Full theme, strict table-column widths, rolldown styles
│   │   └── components/
│   │       ├── VolumeOIPage.jsx
│   │       ├── FuturesTable.jsx
│   │       ├── SpreadsTable.jsx
│   │       └── OptionsTable.jsx
│   ├── .env                    # REACT_APP_BACKEND_URL
│   └── package.json
│
└── memory/
    ├── PRD.md
    ├── OPTIONS_TAB_PRODUCT_SPEC.md
    └── Eris_Options_Tab_Product_Spec_v2.0.docx
""")
add_para(doc, "Stack: React + FastAPI + MongoDB. Supervisor manages both services with hot-reload.")

# 3. Product Requirements
add_heading(doc, "3. Product Requirements", 1)

add_heading(doc, "3.1 Futures Tab", 2)
for b in [
    "11 product groups (1Y → 30Y), each expandable with contract rows (Jun/Sep quarterly)",
    "Columns: Product, Fixed Rate, Code, # Trades, Volume, OI, Net Chg, NPV, Par Rate, Price",
    "Front Months Subtotal + Total rows",
    "Live-scraped with 5-minute cache; mock fallback on failure",
]:
    add_bullet(doc, b)

add_heading(doc, "3.2 Future Spreads Tab", 2)
for b in [
    "Eris/Treasury spreads (2Y, 5Y, 10Y, 30Y) + Eris Curve spreads (2Y/5Y, 5Y/10Y)",
    "Columns: Spread Name, Globex, Bloomberg, Ratio Leg 1/2, # Trades, Volume, Leg prices, Spread (bp)",
]:
    add_bullet(doc, b)

add_heading(doc, "3.3 Options Tab", 2)
for b in [
    "Covers tenors 2Y / 5Y / 10Y",
    "Strike counts per contract spec: 2Y = 51, 5Y = 61, 10Y = 51",
    "Strike increments: 2Y = 0.125, 5Y = 0.250, 10Y = 0.500",
    "Delivery convention: Quarterly options deliver into same-month future; Serial months deliver into the NEXT quarterly future (e.g., Jul 2026 → Sep 2026 / U26)",
    "All expiries collapsed by default; click + to expand",
    "Expanded: underlying details, CALLS/STRIKE/PUTS headers, 5 default strikes (ATM ± 2)",
    "Show-All toggle reveals vertical scroller with 51/61/51 strikes",
    "ATM highlighted in amber; ITM cells shaded grey",
]:
    add_bullet(doc, b)

# 4. API
add_heading(doc, "4. API Endpoints", 1)
add_table(doc,
    ["Method", "Path", "Purpose"],
    [
        ["GET", "/api/voi/futures?tradeDate=YYYY-MM-DD", "Futures outrights (live + mock)"],
        ["GET", "/api/voi/spreads?tradeDate=YYYY-MM-DD", "Future spreads"],
        ["GET", "/api/voi/options?tradeDate=YYYY-MM-DD", "Options (Black-76, ATM from live futures)"],
        ["GET", "/api/download/product-spec",            "Markdown download"],
        ["GET", "/api/download/product-spec-word",       "Word (.docx) download"],
    ])
add_para(doc, "All routes prefixed with /api per K8s ingress convention. 5-minute cache keyed by trade_date.",
         size=10, italic=True, color=GREY)

# 5. Data Models
add_heading(doc, "5. Data Models", 1)

add_heading(doc, "5.1 Options Response Schema", 2)
add_code_block(doc, '''{
  "products": [
    {
      "tenor": "2Y",
      "label": "Options on 2Y Eris SOFR Swap Futures",
      "product_code": "YIT",
      "expiries": [
        {
          "name": "2Y May 2026 - YITK6",
          "itc_root": "YITK6",
          "expiry_date": "2026-05-13",
          "dte": 23,
          "underlying_code": "YITM26",
          "underlying_settlement": 98.9225,
          "underlying_volume": 106,
          "underlying_oi": 51769,
          "total_trades": 409,
          "total_volume": 31635,
          "total_oi": 192013,
          "total_oi_net_chg": "+10,216",
          "atm_strike": 98.875,
          "strikes": [ /* see 5.2 */ ]
        }
      ]
    }
  ],
  "trade_date": "2026-04-20"
}''')

add_heading(doc, "5.2 Per-Side Strike Object (calls / puts)", 2)
add_table(doc,
    ["Field", "Type", "Description"],
    [
        ["trades",     "int",    "# trades today"],
        ["volume",     "int",    "Today's volume"],
        ["oi",         "int",    "Open interest"],
        ["oi_net_chg", "string", 'Comma-formatted signed change, e.g. "+1,619"'],
        ["settlement", "float",  "Settlement price (3dp)"],
        ["impl_vol",   "float",  "Implied volatility %"],
        ["delta",      "float",  "Black-76 delta (3dp)"],
        ["gamma",      "float",  "Black-76 gamma (4dp)"],
        ["vega",       "float",  "Black-76 vega (4dp, per 1.00 sigma)"],
        ["bid / ask",  "float",  "Market bid / ask (4dp)"],
        ["theo",       "float",  "Theoretical price (4dp)"],
        ["spread",     "float",  "Bid-ask spread (4dp)"],
        ["otm_bp",     "float",  "|K - F| × 1000 / DV01 (OTM side only)"],
        ["itc_code",   "string", "{ROOT} {C|P}{strike*1000 5-digit int}, e.g. YITK6 P98625"],
        ["bbg_code",   "string", "{ROOT}{C|P} {strike}, e.g. YITK6P 98.625"],
    ])

# 6. Pricing Engine
add_heading(doc, "6. Pricing Engine — Black-76", 1)
add_para(doc,
    "All per-strike quantities derive from a deterministic Black-76 generator seeded at 42 for "
    "reproducible mock data.")
add_code_block(doc,
"""def black76_price(F, K, T, sigma, r=0.04, opt='call'):
    d1 = (ln(F/K) + 0.5 * sigma^2 * T) / (sigma * sqrt(T))
    d2 = d1 - sigma * sqrt(T)
    disc = exp(-r*T)
    call = disc * (F*N(d1) - K*N(d2))
    put  = disc * (K*N(-d2) - F*N(-d1))
""")
add_bullet(doc, "σ = σ_atm + 0.4 · m² / (σ_atm · √T) where m = (K−F)/F", bold_prefix="Smile: ")
add_bullet(doc, "F pulled from live futures scrape for matching delivery contract; fallback to static defaults per tenor/quarterly code",
           bold_prefix="ATM anchor: ")
add_bullet(doc, "Scaled by Gaussian activity factor exp(-½·z²) with z = (K-F)/(σ·F·√T)",
           bold_prefix="Mock liquidity: ")

add_heading(doc, "DV01 per tenor (used in OTM BP formula)", 2)
add_table(doc,
    ["Tenor", "DV01 ($ per bp per contract)"],
    [["2Y", "20"], ["5Y", "48"], ["10Y", "95"]])

# 7. UI / UX
add_heading(doc, "7. UI / UX", 1)

add_heading(doc, "7.1 Options Tab Column Layout (15 cols, fixed-width)", 2)
add_table(doc,
    ["#", "Column", "Width", "Section"],
    [
        ["1",  "Trades",   "54",  "CALLS (activity)"],
        ["2",  "Volume",   "72",  "CALLS"],
        ["3",  "Open Int", "78",  "CALLS"],
        ["4",  "OI Chg",   "72",  "CALLS (divider →)"],
        ["5",  "Settle",   "70",  "CALLS (pricing)"],
        ["6",  "OTM BP",   "58",  "CALLS"],
        ["7",  "Delta",    "54",  "CALLS"],
        ["8",  "Strike",   "82",  "STRIKE (amber)"],
        ["9",  "Delta",    "54",  "PUTS (pricing)"],
        ["10", "OTM BP",   "58",  "PUTS"],
        ["11", "Settle",   "70",  "PUTS (divider →)"],
        ["12", "Trades",   "54",  "PUTS (activity)"],
        ["13", "Volume",   "72",  "PUTS"],
        ["14", "Open Int", "78",  "PUTS"],
        ["15", "OI Chg",   "72",  "PUTS"],
    ])
for b in [
    "Call and Put column orderings are parallel, NOT mirrored",
    "Thick dark vertical border (#334155, 3px) divides activity from pricing on both sides",
    "All data and headers are center-aligned",
    "All numeric fields are comma-formatted (incl. OI change: '+10,216')",
]:
    add_bullet(doc, b)

add_heading(doc, "7.2 Color Scheme", 2)
add_table(doc,
    ["Zone", "Background", "Text", "Border"],
    [
        ["CALLS header",  "#DBEAFE", "#1E40AF", "#93C5FD"],
        ["STRIKE header", "#FEF3C7", "#92400E", "#FCD34D"],
        ["PUTS header",   "#DCFCE7", "#166534", "#86EFAC"],
        ["Tenor banner",  "#FEF3C7", "#78350F", "#FDE68A"],
        ["Expiry row",    "#DBEAFE", "#1E3A8A", "#93C5FD"],
        ["ATM row",       "#FEF9C3", "—",       "—"],
        ["ATM strike",    "#FBBF24", "#1A1A1A", "—"],
        ["ITM cells",     "#F3F4F6", "#6B7280", "—"],
    ])

add_heading(doc, "7.3 Strike Rolldown", 2)
add_para(doc,
    "Clicking any strike price (rendered in dark-blue bold #1E3A8A) opens an inline detail panel "
    "spanning the parent table's colgroup with a 7 | 1 | 7 cell split.")
for b in [
    "Rolldown frame background: very light blue (#EFF6FF)",
    "CALL panel (7 cols): light-blue banner matching CALLS header; Details / Price / Greeks",
    "STRIKE chip (1 col): compact amber pill with strike value",
    "PUT panel (7 cols): light-green banner matching PUTS header; same 3 sections",
    "Opening a new strike auto-closes the previously opened one (single-active state per expiry)",
    "Panel body uses a 1.55fr / 1fr / 1fr grid so Details has room for Bbg/ITC codes",
]:
    add_bullet(doc, b)

add_heading(doc, "Rolldown section contents", 3)
add_table(doc,
    ["Section", "Fields"],
    [
        ["Details", "Bbg Code, ITC Code"],
        ["Price",   "Bid, Ask, Theo, Bid-Ask Spread"],
        ["Greeks",  "Delta, Gamma, Vega"],
    ])

# 8. Code formats
add_heading(doc, "8. Code Formats", 1)

add_heading(doc, "ITC (Eris market data)", 2)
add_code_block(doc, "Example: YITK6 P98625\n\n"
                    "YIT   = product code (2Y=YIT, 5Y=YIW, 10Y=YIY)\n"
                    "K     = option expiry month code (CME: F G H J K M N Q U V X Z)\n"
                    "6     = year digit (2026 -> '6')\n"
                    "P/C   = put / call\n"
                    "98625 = strike * 1000, zero-padded to 5 digits")

add_heading(doc, "Bloomberg", 2)
add_code_block(doc, "Example: YITK6P 98.625\n\n"
                    "Same root prefix + C/P,  space,  decimal strike")

# 9. Setup
add_heading(doc, "9. Setup & Run", 1)

add_heading(doc, "Backend", 2)
add_code_block(doc,
"""cd /app/backend
pip install -r requirements.txt
# .env:  MONGO_URL, DB_NAME, CORS_ORIGINS
supervisorctl restart backend""")

add_heading(doc, "Frontend", 2)
add_code_block(doc,
"""cd /app/frontend
yarn install
# .env:  REACT_APP_BACKEND_URL
supervisorctl restart frontend""")

# 10. Testing Checklist
add_heading(doc, "10. Testing Checklist", 1)
for b in [
    "All three tabs load without error",
    "Options tab tenor banners show '2Y/5Y/10Y Eris options — {code}'",
    "Expiry rows show '{tenor} {month} {year} - {ITC_ROOT}', e.g. '2Y May 2026 - YITK6'",
    "Strike counts: 51 / 61 / 51 per tenor",
    "Quarterly (Jun) options → same-month futures; serial (Jul/Aug) → next quarterly (U26)",
    "All columns center-aligned; OI Chg comma-formatted with signed +/-",
    "Dark divider between OI Chg & Settle (calls); between Settle & Trades (puts)",
    "Strike click opens rolldown; opening another closes previous",
    "CALL panel aligns with CALLS header; PUT panel aligns with PUTS header",
    "Bid / Ask / Theo / Bid-Ask Spread values align on same x-position",
    "Word-doc download endpoint serves valid .docx",
]:
    add_bullet(doc, b)

# 11. Backlog
add_heading(doc, "11. Future Enhancements (Backlog)", 1)
for tag, text in [
    ("P1  ", "Vol Surface heatmap (implied vol % by strike × expiry) beneath each tenor"),
    ("P2  ", "Live options feed (CME Direct / Eris Exchange API) to replace Black-76 mock"),
    ("P2  ", "Keyboard navigation: ↑ / ↓ step active strike, Esc closes rolldown"),
    ("P2  ", "Copy-to-clipboard icons on ITC / Bbg codes in rolldown"),
    ("P3  ", "Refactor OptionsTable.jsx into <ExpiryRow>, <StrikeRow>, <StrikeDetailRow>"),
    ("P3  ", "Persistent user preferences (date, expanded expiries) via localStorage"),
]:
    add_bullet(doc, text, bold_prefix=tag)

# 12. Changelog
add_heading(doc, "12. Changelog", 1)
add_heading(doc, "Apr 20, 2026 — Rolldown Redesign (Passes 2–5)", 2, color=AMBER)
for b in [
    "Column rename pass: '# Trades → Trades', 'OI → Open Int', 'Net Chg → OI Chg'",
    "IV column replaced with OTM BP using formula |K-F| × 1000 / DV01",
    "Puts reordered to match call-side pattern (Delta, OTM BP, Settle ‖ Trades, Volume, Open Int, OI Chg)",
    "Dark vertical divider between activity & pricing groups",
    "Orange banner text: 'Eris SOFR Futures' → 'Eris options'",
    "Expiry label format now includes ITC root: '2Y May 2026 - YITK6'",
    "All volume & OI-change numbers comma-formatted",
    "Strike prices now clickable (dark-blue bold) with rolldown panel",
    "Rolldown uses 3 colSpan cells (7|1|7) aligning with CALLS / STRIKE / PUTS",
    "Light-blue rolldown frame with white inner panels",
    "CALL / PUT banners match main-header color scheme",
    "Bbg code format: YITK6P 98.625; ITC format: YITK6 P98625",
    "Bid-Ask Spread value aligns with Bid/Ask/Theo (detail-k widened)",
    "Details section widened (1.55fr) so codes don't overlap Price section",
]:
    add_bullet(doc, b)

add_heading(doc, "Apr 16, 2026 — Options Tab Initial Build", 2, color=AMBER)
for b in [
    "Mock Black-76 engine, 51/61/51 strike counts per tenor",
    "Quarterly vs serial delivery logic",
    "Nested-table alignment with fixed flex widths",
    "Downloadable .docx product spec via python-docx",
]:
    add_bullet(doc, b)

# ── Save ─────────────────────────────────────────────────────────────────
OUT.parent.mkdir(parents=True, exist_ok=True)
doc.save(str(OUT))
print(f"Generated: {OUT}")
