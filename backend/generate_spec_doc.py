"""
Generates the Eris Options Tab Product Spec as a Word (.docx) file.
Run: python generate_spec_doc.py
"""
from docx import Document
from docx.shared import Pt, RGBColor, Inches, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import os

OUTPUT_PATH = os.path.join(os.path.dirname(__file__), "..", "memory", "Eris_Options_Tab_Product_Spec_v2.0.docx")

# ── helpers ────────────────────────────────────────────────────────────────────

def set_cell_bg(cell, hex_color):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_color)
    tcPr.append(shd)

def add_heading(doc, text, level=1, color=None):
    h = doc.add_heading(text, level=level)
    h.alignment = WD_ALIGN_PARAGRAPH.LEFT
    if color:
        for run in h.runs:
            run.font.color.rgb = RGBColor.from_string(color)
    return h

def add_para(doc, text, bold=False, italic=False, size=10, color=None, indent=0):
    p = doc.add_paragraph()
    if indent:
        p.paragraph_format.left_indent = Inches(indent * 0.25)
    run = p.add_run(text)
    run.bold = bold
    run.italic = italic
    run.font.size = Pt(size)
    if color:
        run.font.color.rgb = RGBColor.from_string(color)
    return p

def add_note(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.25)
    run = p.add_run("NOTE: ")
    run.bold = True
    run.font.size = Pt(9)
    run.font.color.rgb = RGBColor(0x92, 0x40, 0x0E)
    run2 = p.add_run(text)
    run2.font.size = Pt(9)
    run2.italic = True
    run2.font.color.rgb = RGBColor(0x78, 0x35, 0x00)
    return p

def add_table(doc, headers, rows, col_widths=None, header_bg="2563EB", header_fg="FFFFFF"):
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.LEFT

    # Header row
    hdr = table.rows[0]
    for i, h in enumerate(headers):
        cell = hdr.cells[i]
        set_cell_bg(cell, header_bg)
        p = cell.paragraphs[0]
        run = p.add_run(h)
        run.bold = True
        run.font.size = Pt(9)
        run.font.color.rgb = RGBColor.from_string(header_fg)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER

    # Data rows
    for ri, row in enumerate(rows):
        tr = table.rows[ri + 1]
        bg = "F8FAFC" if ri % 2 == 0 else "FFFFFF"
        for ci, val in enumerate(row):
            cell = tr.cells[ci]
            set_cell_bg(cell, bg)
            p = cell.paragraphs[0]
            run = p.add_run(str(val))
            run.font.size = Pt(9)

    if col_widths:
        for i, w in enumerate(col_widths):
            for row in table.rows:
                row.cells[i].width = Inches(w)
    return table

def add_code_block(doc, code_text):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.25)
    run = p.add_run(code_text)
    run.font.name = "Courier New"
    run.font.size = Pt(8.5)
    run.font.color.rgb = RGBColor(0x1F, 0x2D, 0x3D)
    p.paragraph_format.space_after = Pt(4)
    return p

# ── Document ───────────────────────────────────────────────────────────────────

doc = Document()

# Page margins
for section in doc.sections:
    section.top_margin    = Cm(2)
    section.bottom_margin = Cm(2)
    section.left_margin   = Cm(2.5)
    section.right_margin  = Cm(2.5)

# Default font
doc.styles["Normal"].font.name = "Calibri"
doc.styles["Normal"].font.size = Pt(10)

# ── Cover block ────────────────────────────────────────────────────────────────
title = doc.add_heading("Eris Futures — Options Tab", 0)
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
for run in title.runs:
    run.font.color.rgb = RGBColor(0x1E, 0x3A, 0x8A)

sub = doc.add_paragraph()
sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = sub.add_run("Product Specification  |  Version 2.0  |  April 17, 2026")
r.font.size = Pt(11)
r.font.color.rgb = RGBColor(0x57, 0x63, 0x6E)
r.bold = True

add_table(doc,
    headers=["Field", "Value"],
    rows=[
        ["Product Name",      "Eris Futures Volume, Open Interest & Settlement Prices"],
        ["Feature Name",      "Options Tab — 2Y / 5Y / 10Y SOFR Swap Futures Options Display"],
        ["Version",           "2.0"],
        ["Status",            "Live — Mock Data (Day 1)"],
        ["URL",               "https://eris-options-tab.preview.emergentagent.com"],
        ["Confidentiality",   "Confidential — Internal Use Only"],
        ["Date",              "April 17, 2026"],
        ["Author",            "Eris / Emergent AI"],
    ],
    col_widths=[2.0, 4.5],
    header_bg="1E3A8A"
)
doc.add_paragraph()

# ── 1. Purpose ─────────────────────────────────────────────────────────────────
add_heading(doc, "1. Purpose & Background", 1, "1E3A8A")
add_para(doc, "The Eris Futures VOI page surfaces trading activity for Futures (outrights) and Future Spreads. "
              "This specification documents the Options tab — a third tab added to the same page — which displays "
              "options volume, open interest, settlement prices, implied volatility, and delta for three SOFR swap futures tenors:")
for t in ["2Y Eris SOFR Swap Futures (YIT)", "5Y Eris SOFR Swap Futures (YIW)", "10Y Eris SOFR Swap Futures (YIY)"]:
    p = doc.add_paragraph(t, style="List Bullet")
    p.paragraph_format.left_indent = Inches(0.25)
add_note(doc, "Day 1 principle: additive only — no new pages, no URL changes. The Options tab is a new "
              "tab within the existing /volumeopeninterest page. Futures and Future Spreads tabs are unchanged.")

# ── 2. UX Overview ─────────────────────────────────────────────────────────────
add_heading(doc, "2. UX Interaction Model", 1, "1E3A8A")
add_heading(doc, "2.1 Default State (Page Load)", 2, "374151")
add_para(doc, "When the Options tab is selected, all expiry rows start collapsed. The user sees:")
rows_2_1 = [
    ["Orange banner row",     "Always visible", "2Y / 5Y / 10Y Eris SOFR Futures — YIT/YIW/YIY"],
    ["Blue expiry rows",      "Always visible, collapsed (+)", "Shows: Name | # Trades | Volume | OI | Net Chg"],
    ["Strike rows",           "Hidden until + clicked", "Appears only inside expanded expiry"],
    ["Column headers",        "Hidden until + clicked", "CALLS | STRIKE | PUTS appear inside each dropdown"],
    ["Grand Total row",       "Always visible", "Sums all tenors × all expiries"],
]
add_table(doc, ["Row Type", "Default State", "Description"], rows_2_1,
          col_widths=[1.8, 1.8, 3.0], header_bg="1E40AF")
doc.add_paragraph()

add_heading(doc, "2.2 Expand an Expiry (Click +)", 2, "374151")
add_para(doc, "Clicking + on any expiry row reveals, in order:")
steps = [
    "Underlying details row (orange): Underlying code | Settlement price | Volume | OI",
    "CALLS | STRIKE | PUTS header row (column group labels)",
    "# Tr. / Volume / OI / Net Chg / Settle / IV% / Delta / Price column sub-headers",
    "5 default strike rows (ATM centered, amber; ITM cells grey)",
    "▼ Show All N Strikes toggle button",
]
for i, s in enumerate(steps, 1):
    p = doc.add_paragraph(f"{i}. {s}")
    p.paragraph_format.left_indent = Inches(0.25)
    p.runs[0].font.size = Pt(10)

add_heading(doc, "2.3 Show All Strikes Toggle", 2, "374151")
add_table(doc,
    ["Button State", "Label", "Action"],
    [
        ["Default (5 strikes visible)", "▼ Show All N Strikes", "Replaces 5 flat rows with a vertical scroller (max-height 380px) containing ALL N strikes"],
        ["Scroller active",             "▲ Show Default (5 Strikes)", "Collapses scroller back to 5 flat rows"],
    ],
    col_widths=[1.8, 1.8, 3.0], header_bg="2563EB"
)
doc.add_paragraph()

# ── 3. Layout ──────────────────────────────────────────────────────────────────
add_heading(doc, "3. Table Layout & Colour Coding", 1, "1E3A8A")
add_heading(doc, "3.1 Row Type Colour Reference", 2, "374151")
add_table(doc,
    ["Row Type", "Background", "Border", "Description"],
    [
        ["Tenor label row",     "#FEF3C7 (light amber)",  "top: 8px #FFF, bottom: 2px #FDE68A",  "One per tenor; always visible; shows '2Y Eris SOFR Futures — YIT'"],
        ["Expiry / totals row", "#DBEAFE (light blue)",   "top: 3px #FFF, bottom: 1px #93C5FD",  "One per expiry month; full-width blue; clickable"],
        ["Underlying row",      "#FEF3C7 (light amber)",  "top: 1px #FDE68A, bottom: 2px #FDE68A","Inside dropdown; shows delivery underlying details"],
        ["Strike row (OTM)",    "#FFFFFF (white)",         "bottom: 1px #F3F4F6",                 "Standard strike row"],
        ["Strike row (ATM)",    "#FEF9C3 (yellow)",        "—",                                   "At-the-money row — full amber background"],
        ["ITM call cells",      "#F3F4F6 (light grey)",   "—",                                   "Applied to call-side cells when strike < ATM"],
        ["ITM put cells",       "#F3F4F6 (light grey)",   "—",                                   "Applied to put-side cells when strike > ATM"],
        ["ATM strike cell",     "#FBBF24 (amber)",         "—",                                   "Centre strike price cell for ATM row"],
        ["Show All button row", "#F8FAFC",                 "—",                                   "Below strike rows; contains toggle button"],
        ["Grand Total row",     "#F8FAFC",                 "top: 2px #DEE2E6",                    "Bottom of table; sums all tenors + expiries"],
    ],
    col_widths=[1.6, 1.5, 1.9, 2.6], header_bg="374151"
)
doc.add_paragraph()

add_heading(doc, "3.2 Column Structure (15 Columns)", 2, "374151")
add_table(doc,
    ["#", "Name", "Side", "Align", "Width (px)", "Day 1"],
    [
        ["1",  "# Tr.",   "Calls",  "Right",  "50",  "✓"],
        ["2",  "Volume",  "Calls",  "Right",  "68",  "✓"],
        ["3",  "OI",      "Calls",  "Right",  "74",  "✓"],
        ["4",  "Net Chg", "Calls",  "Right",  "68",  "✓"],
        ["5",  "Settle",  "Calls",  "Right",  "68",  "✓"],
        ["6",  "IV %",    "Calls",  "Right",  "58",  "✓"],
        ["7",  "Delta",   "Calls",  "Right",  "54",  "✓"],
        ["8",  "Price",   "Strike", "Center", "78",  "✓"],
        ["9",  "Delta",   "Puts",   "Right",  "54",  "✓"],
        ["10", "IV %",    "Puts",   "Right",  "58",  "✓"],
        ["11", "Settle",  "Puts",   "Right",  "68",  "✓"],
        ["12", "Net Chg", "Puts",   "Right",  "68",  "✓"],
        ["13", "OI",      "Puts",   "Right",  "74",  "✓"],
        ["14", "Volume",  "Puts",   "Right",  "68",  "✓"],
        ["15", "# Tr.",   "Puts",   "Right",  "50",  "✓"],
    ],
    col_widths=[0.3, 0.9, 0.7, 0.7, 0.9, 0.6], header_bg="374151"
)
doc.add_paragraph()

# ── 4. Contract Specs ──────────────────────────────────────────────────────────
add_heading(doc, "4. Tenor & Contract Specifications", 1, "1E3A8A")
add_table(doc,
    ["Tenor", "Globex Code", "Strike Increment", "Half Range", "Strikes per Expiry", "# Expiries"],
    [
        ["2Y",  "YIT", "0.125", "25", "51  (ATM ± 25)", "4"],
        ["5Y",  "YIW", "0.250", "30", "61  (ATM ± 30)", "4"],
        ["10Y", "YIY", "0.500", "25", "51  (ATM ± 25)", "4"],
    ],
    col_widths=[0.6, 1.1, 1.3, 1.1, 1.7, 1.1], header_bg="1E40AF"
)
doc.add_paragraph()

# ── 5. Delivery Convention ─────────────────────────────────────────────────────
add_heading(doc, "5. Delivery / Underlying Convention  ★ KEY SPEC ★", 1, "9F1239")
add_para(doc,
    "Options on Eris SOFR Swap Futures deliver into the underlying future of the same (or next) "
    "quarterly effective month. This is NOT the option expiry month — it is the delivery quarter.",
    bold=True)
doc.add_paragraph()

add_heading(doc, "5.1 Rule", 2, "374151")
add_table(doc,
    ["Option Expiry Month Type", "Delivers Into", "Example"],
    [
        ["Quarterly  (Mar, Jun, Sep, Dec)", "Same quarter's future",  "Jun 2026 options → YITM26 (Jun future)"],
        ["Serial  (Jan, Feb, Apr, May, Jul, Aug, Oct, Nov)", "NEXT quarterly future", "Jul 2026 options → YITU26 (Sep future)"],
    ],
    col_widths=[2.5, 1.8, 2.3], header_bg="9F1239", header_fg="FFFFFF"
)
doc.add_paragraph()

add_heading(doc, "5.2 CME Month Codes", 2, "374151")
add_table(doc,
    ["Month", "CME Code", "Quarter"],
    [
        ["March",    "H", "Q1"],
        ["June",     "M", "Q2"],
        ["September","U", "Q3"],
        ["December", "Z", "Q4"],
    ],
    col_widths=[1.5, 1.2, 1.2], header_bg="374151"
)
doc.add_paragraph()

add_heading(doc, "5.3 Current 4-Expiry Schedule (from Apr 17, 2026 trade date)", 2, "374151")
add_table(doc,
    ["Option Expiry", "Month Type", "Delivery Future", "2Y Code", "5Y Code", "10Y Code"],
    [
        ["May 2026",  "Serial",    "Jun 2026 (M26)", "YITM26", "YIWM26", "YIYM26"],
        ["Jun 2026",  "Quarterly", "Jun 2026 (M26)", "YITM26", "YIWM26", "YIYM26"],
        ["Jul 2026",  "Serial",    "Sep 2026 (U26)", "YITU26", "YIWU26", "YIYU26"],
        ["Aug 2026",  "Serial",    "Sep 2026 (U26)", "YITU26", "YIWU26", "YIYU26"],
    ],
    col_widths=[1.1, 1.1, 1.5, 0.9, 0.9, 0.9], header_bg="1E40AF"
)
doc.add_paragraph()

add_heading(doc, "5.4 Impact on ATM Strike", 2, "374151")
add_para(doc, "Because serial and quarterly expiries reference DIFFERENT underlying futures, their ATM strikes differ:")
add_table(doc,
    ["Expiry", "Underlying", "Settlement", "ATM (2Y)", "ATM (5Y)", "ATM (10Y)"],
    [
        ["May / Jun 2026", "M26", "98.9225 / 98.4450 / 99.1300", "98.875", "98.500", "99.000"],
        ["Jul / Aug 2026", "U26", "98.9963 / 98.4228 / 99.0004", "99.000", "98.500", "99.000"],
    ],
    col_widths=[1.3, 0.8, 2.3, 0.9, 0.9, 0.9], header_bg="374151"
)
doc.add_paragraph()

# ── 6. Data & Calculations ─────────────────────────────────────────────────────
add_heading(doc, "6. Data Flow & Calculation Details", 1, "1E3A8A")
add_heading(doc, "6.1 End-to-End Data Flow", 2, "374151")
add_code_block(doc,
"""Browser Request
  └─► GET /api/voi/options?tradeDate=YYYY-MM-DD
        │
        ├─► get_futures(tradeDate)          # Fetch live futures data (scrape or mock fallback)
        │     └─► Extract per-contract prices by CME suffix (M26, U26, Z26 ...)
        │           settlement_prices = { "YIT_M26": 98.9225, "YIT_U26": 98.9963,
        │                                 "YIW_M26": 98.4450, "YIW_U26": 98.4228, ... }
        │
        └─► generate_options_data(tradeDate, settlement_prices)
              │
              ├─► For each tenor (2Y, 5Y, 10Y):
              │     ├─► get_upcoming_expiries(tradeDate, n=4)   # IMM Wed − 5 biz days
              │     └─► For each expiry month:
              │           ├─► get_delivery_future(expiry_month, expiry_year)
              │           │     → (cme_code, yr_2d, fut_year)
              │           ├─► F = settlement_prices["YIT_M26"] or ["YIT_U26"]  (fallback: default_prices)
              │           ├─► ATM = round(F / increment) * increment
              │           └─► generate 51 or 61 strikes via Black-76
              │
              └─► Return JSON  →  React frontend renders OptionsTable.jsx""")

add_heading(doc, "6.2 Delivery Future Lookup Algorithm", 2, "374151")
add_code_block(doc,
"""QUARTERLY_MONTHS = {3: 'H', 6: 'M', 9: 'U', 12: 'Z'}

def get_delivery_future(expiry_month, expiry_year):
    for q_month in sorted(QUARTERLY_MONTHS):   # [3, 6, 9, 12]
        if expiry_month <= q_month:
            return QUARTERLY_MONTHS[q_month], str(expiry_year)[-2:], expiry_year
    # Past December → wraps to March of next year
    return 'H', str(expiry_year + 1)[-2:], expiry_year + 1

# Examples:
# get_delivery_future(5, 2026)  → ('M', '26', 2026)  → YITM26
# get_delivery_future(6, 2026)  → ('M', '26', 2026)  → YITM26  (quarterly: same month)
# get_delivery_future(7, 2026)  → ('U', '26', 2026)  → YITU26
# get_delivery_future(11, 2026) → ('Z', '26', 2026)  → YITZ26""")

add_heading(doc, "6.3 Strike Generation", 2, "374151")
add_code_block(doc,
"""ATM = round(round(F / increment) * increment, 3)
# where F = underlying settlement for this expiry's delivery future

strikes = []
for k in range(-half_range, half_range + 1):   # e.g. range(-25, 26) for 2Y/10Y
    K = round(ATM + k * increment, 3)
    strikes.append(Strike(
        price       = K,
        is_atm      = (k == 0),
        atm_index   = k,          # 0=ATM, +ve=above ATM, -ve=below ATM
        is_default_visible = (abs(k) <= 2),   # only centre 5 shown by default
        **black76_calculations(F, K, T, base_iv)
    ))

# Counts per tenor:
#   2Y (YIT): half_range=25 → 51 strikes
#   5Y (YIW): half_range=30 → 61 strikes
#   10Y (YIY): half_range=25 → 51 strikes""")

add_heading(doc, "6.4 Black-76 Model", 2, "374151")
add_para(doc, "All option prices, IV, and delta are computed using the Black-76 model:", bold=True)
add_code_block(doc,
"""# Inputs
F      = underlying futures settlement price
K      = strike price
T      = time to expiry in years  (max(DTE / 365.25, 1/365))
r      = 0.04  (discount rate — constant across all tenors/expiries)
base_iv = tenor-specific base implied vol (2Y: 35%, 5Y: 32%, 10Y: 28%)

# Volatility smile adjustment (adds wing curvature)
moneyness = (K - F) / F
smile     = 0.4 * moneyness² / max(base_iv * sqrt(T), 0.001)
iv        = max(base_iv + smile + noise, 0.05)    # noise: ±0.8% per expiry

# Black-76 formulas
d1 = (ln(F/K) + 0.5 * iv² * T) / (iv * sqrt(T))
d2 = d1 - iv * sqrt(T)

call_price = exp(-r*T) * (F * N(d1) - K * N(d2))
put_price  = exp(-r*T) * (K * N(-d2) - F * N(-d1))

call_delta = exp(-r*T) * N(d1)
put_delta  = exp(-r*T) * (N(d1) - 1)   # always negative""")

add_heading(doc, "6.5 Expiry Date Calculation (IMM Rule)", 2, "374151")
add_code_block(doc,
"""def get_imm_wednesday(year, month):
    first = date(year, month, 1)
    days_to_wed = (2 - first.weekday()) % 7   # first Wednesday of month
    return first + timedelta(days=days_to_wed + 14)  # third Wednesday

# Option expiry = 3rd Wednesday of expiry month − 5 business days
option_expiry = get_imm_wednesday(year, month) - timedelta(days=5)""")

add_heading(doc, "6.6 ITM / OTM Classification", 2, "374151")
add_table(doc,
    ["atm_index value", "Strike Position", "Call side", "Put side"],
    [
        ["< 0  (negative)", "Below ATM",   "ITM call → grey cells", "OTM put → white cells"],
        ["= 0",             "ATM",         "ATM row → full amber",   "ATM row → full amber"],
        ["> 0  (positive)", "Above ATM",   "OTM call → white cells", "ITM put → grey cells"],
    ],
    col_widths=[1.3, 1.3, 2.0, 2.0], header_bg="374151"
)
doc.add_paragraph()

add_heading(doc, "6.7 Expiry Row Totals (Calls + Puts Combined)", 2, "374151")
add_code_block(doc,
"""# All metrics aggregate CALLS + PUTS across ALL strikes in the expiry
total_trades   = sum(s.calls.trades  + s.puts.trades   for s in all_strikes)
total_volume   = sum(s.calls.volume  + s.puts.volume   for s in all_strikes)
total_oi       = sum(s.calls.oi      + s.puts.oi       for s in all_strikes)
total_oi_chg   = sum(parse_int(s.calls.oi_net_chg)
                   + parse_int(s.puts.oi_net_chg)      for s in all_strikes)""")

add_heading(doc, "6.8 Settlement Prices — Cache Behaviour", 2, "374151")
add_code_block(doc,
"""# In-memory cache keyed by trade date
cache["opt_2026-04-17"] = { ...response... }
TTL = 300 seconds (5 minutes)

# Futures settlement price extraction from live/mock data:
for contract in futures_contracts:
    suffix = re.search(r'([HMUZ])(\d{2})$', contract.code)  # e.g. "M26"
    settlement_prices[f"{tenor_code}_{suffix}"] = contract.price
    settlement_prices[f"{tenor_code}_{suffix}_vol"] = contract.volume
    settlement_prices[f"{tenor_code}_{suffix}_oi"]  = contract.oi

# Fallback default prices (when live scrape fails):
default_prices = {
  "2Y":  {"H": 98.9500, "M": 98.9225, "U": 98.9963, "Z": 98.9200},
  "5Y":  {"H": 98.4200, "M": 98.4450, "U": 98.4228, "Z": 98.4000},
  "10Y": {"H": 99.0800, "M": 99.1300, "U": 99.0004, "Z": 98.9500},
}""")

# ── 7. Mock Data Spec ──────────────────────────────────────────────────────────
add_heading(doc, "7. Mock Data Specifications (Day 1)", 1, "1E3A8A")
add_heading(doc, "7.1 Underlying Settlement Data (Mock)", 2, "374151")
add_table(doc,
    ["Contract", "Code", "Price", "Volume", "OI", "Note"],
    [
        ["2Y Jun 2026",  "YITM26", "98.9225", "106",  "51,769",  "Front month — active"],
        ["2Y Sep 2026",  "YITU26", "98.9963", "52",   "54,240",  "Deferred — OI = group total − M26"],
        ["5Y Jun 2026",  "YIWM26", "98.4450", "319",  "87,062",  "Front month — active"],
        ["5Y Sep 2026",  "YIWU26", "98.4228", "152",  "110,925", "Deferred — OI = group total − M26"],
        ["10Y Jun 2026", "YIYM26", "99.1300", "400",  "138,986", "Front month — active"],
        ["10Y Sep 2026", "YIYU26", "99.0004", "127",  "93,523",  "Deferred — OI = group total − M26"],
    ],
    col_widths=[1.1, 1.0, 0.9, 0.8, 0.9, 2.5], header_bg="1E40AF"
)
add_note(doc, "Deferred OI derived by: Group Total OI − Front Month OI. "
              "Example: YIT group OI 106,009 − YITM26 51,769 = YITU26 54,240.")
doc.add_paragraph()

add_heading(doc, "7.2 Black-76 Parameters", 2, "374151")
add_table(doc,
    ["Tenor", "Base IV", "Random Seed", "IV Decay per Expiry", "Discount Rate"],
    [
        ["2Y  (YIT)", "35%", "42 (fixed, deterministic)", "−2% per expiry index", "4%"],
        ["5Y  (YIW)", "32%", "42 (fixed, deterministic)", "−2% per expiry index", "4%"],
        ["10Y (YIY)", "28%", "42 (fixed, deterministic)", "−2% per expiry index", "4%"],
    ],
    col_widths=[1.0, 0.8, 1.8, 1.8, 1.2], header_bg="374151"
)
doc.add_paragraph()

# ── 8. Frontend Layout ─────────────────────────────────────────────────────────
add_heading(doc, "8. Frontend Layout Rules", 1, "1E3A8A")
add_heading(doc, "8.1 Expiry Row Metric Alignment", 2, "374151")
add_para(doc, "All metric columns (# Trades, Volume, OI, Net Chg) in expiry rows AND the Grand Total row "
              "align to exact pixel positions using fixed-width flex layout:")
add_code_block(doc,
"""/* Expiry row inner content wrapper */
.expiry-content  { display: flex; align-items: center; width: 100%; }
.expiry-toggle   { width: 18px; margin-right: 8px; }          /* 26px total */
.expiry-name     { min-width: 180px; margin-right: 12px; }    /* 192px total */
.expiry-metric   { min-width: 125px; }

/* Grand Total row — label = toggle + name combined = 26 + 192 = 218px */
.total-content   { display: flex; align-items: center; width: 100%; }
.total-label     { min-width: 218px; }
.total-metric    { min-width: 125px; }

/* Result: # Trades at x=558, Volume at x=683, OI at x=808, Net Chg at x=933 */""")

add_heading(doc, "8.2 Vertical Scroller (Show All Strikes)", 2, "374151")
add_code_block(doc,
"""/* .strike-scroller applied to the overflow container */
max-height:       380px;         /* ~15 rows visible at once */
overflow-y:       auto;
overflow-x:       hidden;
scrollbar-gutter: stable;        /* prevents column shift when scrollbar appears */
scrollbar-width:  thin;
scrollbar-color:  #93C5FD #F0F4FF;

/* Inner table uses SAME colgroup pixel widths as outer thead
   → pixel-perfect column alignment even when scrollbar is present */""")

add_heading(doc, "8.3 Key CSS Classes Reference", 2, "374151")
add_table(doc,
    ["CSS Class", "Element", "Purpose"],
    [
        [".tenor-label-row",   "tr",  "Orange section header (8px top border for visual separation)"],
        [".tenor-label-cell",  "td",  "Centred text, 7px padding"],
        [".expiry-row",        "tr",  "Blue expiry/totals row, cursor pointer"],
        [".expiry-full-cell",  "td",  "Table-cell (NOT flex — avoids broken row background)"],
        [".expiry-content",    "div", "Flex wrapper inside td — toggle + name + metrics"],
        [".underlying-row",    "tr",  "Amber inner row, 1px top border (inside dropdown)"],
        [".options-thead-row1","tr",  "CALLS/STRIKE/PUTS — uses td (not th) in tbody, styled to match th"],
        [".options-thead-row2","tr",  "Column sub-headers — td styled as th"],
        [".atm-row",           "tr",  "Full amber (#FEF9C3) background for ATM strike row"],
        [".atm-strike",        "td",  "#FBBF24 centre strike cell for ATM"],
        [".itm",               "td",  "#F3F4F6 background, #6B7280 text for in-the-money cells"],
        [".strike-scroller",   "div", "Overflow container for Show All mode"],
        [".total-content",     "div", "Flex wrapper in total td for metric alignment"],
    ],
    col_widths=[1.8, 0.8, 4.0], header_bg="374151"
)
doc.add_paragraph()

# ── 9. API Reference ───────────────────────────────────────────────────────────
add_heading(doc, "9. API Reference", 1, "1E3A8A")
add_heading(doc, "9.1 GET /api/voi/options", 2, "374151")
add_table(doc,
    ["Parameter", "Type", "Default", "Description"],
    [
        ["tradeDate", "string (YYYY-MM-DD)", "Today", "Trade date for options data generation"],
    ],
    col_widths=[1.2, 1.8, 0.9, 2.7], header_bg="1E40AF"
)
doc.add_paragraph()
add_para(doc, "Response Schema (simplified):", bold=True)
add_code_block(doc,
"""{
  "trade_date": "2026-04-17",
  "products": [
    {
      "type": "underlying",
      "tenor": "2Y",
      "product_code": "YIT",
      "expiries": [
        {
          "name": "2Y Options May 2026",
          "expiry_date": "2026-05-15",
          "dte": 28,
          "underlying_code": "YITM26",        ← per-expiry (not per-tenor)
          "underlying_name": "2Y Jun 2026-2028 SOFR",
          "underlying_settlement": 98.9225,
          "underlying_volume": 106,
          "underlying_oi": 51769,
          "total_trades": 142,
          "total_volume": 2840,
          "total_oi": 18600,
          "total_oi_net_chg": "+320",
          "atm_strike": 98.875,
          "strikes": [
            {
              "strike": 98.875,
              "is_atm": true,
              "atm_index": 0,
              "is_default_visible": true,
              "calls": { "trades":3, "volume":480, "oi":1840, "oi_net_chg":"+120",
                         "settlement":0.284, "impl_vol":34.2, "delta":0.512 },
              "puts":  { "trades":2, "volume":320, "oi":1560, "oi_net_chg":"+80",
                         "settlement":0.271, "impl_vol":34.2, "delta":-0.488 }
            }, ...
          ]
        }, ...    ← 4 expiries per tenor
      ]
    }, ...        ← 3 tenors (2Y, 5Y, 10Y)
  ]
}""")

add_heading(doc, "9.2 GET /api/download/product-spec", 2, "374151")
add_para(doc, "Returns the latest product spec as a downloadable Markdown file.")
add_code_block(doc, "GET https://eris-options-tab.preview.emergentagent.com/api/download/product-spec")

# ── 10. Day 1 Field Status ─────────────────────────────────────────────────────
add_heading(doc, "10. Day 1 Scope — Field Status", 1, "1E3A8A")
add_table(doc,
    ["Field", "Location", "Day 1", "Post Day 1 Plan"],
    [
        ["Tenor label",              "Tenor row",    "✓", "Static"],
        ["Underlying code (per-expiry)", "Dropdown", "✓", "From live feed"],
        ["Underlying settlement",    "Dropdown",     "✓", "From live feed"],
        ["Underlying volume",        "Dropdown",     "✓", "From live feed"],
        ["Underlying OI",            "Dropdown",     "✓", "From live feed"],
        ["Expiry totals (C+P)",      "Expiry row",   "✓", "Static formula"],
        ["Strike price",             "Strike row",   "✓", "Static formula"],
        ["Call/Put Volume",          "Strike row",   "✓", "From live feed"],
        ["Call/Put OI",              "Strike row",   "✓", "From live feed"],
        ["Call/Put Settlement",      "Strike row",   "✓", "From live feed"],
        ["Call/Put IV %",            "Strike row",   "✓", "From live feed"],
        ["Call/Put Delta",           "Strike row",   "✓", "From live feed"],
        ["Put/Call Ratio",           "—",            "✗", "Per expiry — post Day 1"],
        ["Gamma / Theta / Vega",     "—",            "✗", "Greeks in detail popup"],
        ["Vol surface heatmap",      "—",            "✗", "Strike × Expiry IV grid"],
        ["Live options feed",        "—",            "✗", "Needs CME/Eris API credentials"],
    ],
    col_widths=[2.0, 1.2, 0.6, 2.8], header_bg="374151"
)
doc.add_paragraph()

# ── 11. Technical Stack ────────────────────────────────────────────────────────
add_heading(doc, "11. Technical Stack & Key Files", 1, "1E3A8A")
add_table(doc,
    ["File", "Layer", "Purpose"],
    [
        ["backend/server.py",                          "Backend",  "FastAPI app; TENOR_SPECS, get_delivery_future(), generate_options_data(), /api/voi/options endpoint, in-memory cache"],
        ["frontend/src/components/OptionsTable.jsx",   "Frontend", "Main Options component; expand/collapse state, InlineHeaders(), StrikeCells(), Show All scroller, Grand Total row"],
        ["frontend/src/App.css",                       "Frontend", "All options-specific CSS: row colours, flex layouts, scroller, ITM, ATM, alignment classes"],
        ["frontend/src/components/VolumeOIPage.jsx",   "Frontend", "Tab switcher; passes tradeDate prop to OptionsTable"],
        ["memory/OPTIONS_TAB_PRODUCT_SPEC.md",         "Docs",     "Machine-readable Markdown version of this spec (served via /api/download/product-spec)"],
    ],
    col_widths=[2.8, 0.9, 3.0], header_bg="1E3A8A"
)
doc.add_paragraph()

# ── Footer ─────────────────────────────────────────────────────────────────────
doc.add_paragraph()
hr = doc.add_paragraph("─" * 90)
hr.runs[0].font.color.rgb = RGBColor(0xDE, 0xE2, 0xE6)
footer = doc.add_paragraph()
footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = footer.add_run("Eris Options Tab Product Spec  |  Version 2.0  |  April 17, 2026  |  Confidential")
r.font.size = Pt(8)
r.font.color.rgb = RGBColor(0x9C, 0xA3, 0xAF)

# ── Save ───────────────────────────────────────────────────────────────────────
os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
doc.save(OUTPUT_PATH)
print(f"Saved: {OUTPUT_PATH}")
