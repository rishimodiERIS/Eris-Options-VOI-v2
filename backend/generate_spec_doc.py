"""
Generates the Eris Options Tab Product Spec as a Word (.docx) file.
Follows the exact structure of the Rishi Prod Spec template.
Run: python generate_spec_doc.py
"""
from docx import Document
from docx.shared import Pt, RGBColor, Inches, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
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

def set_cell_borders(cell, border_hex="DEE2E6"):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    tcBorders = OxmlElement("w:tcBorders")
    for side in ["top", "left", "bottom", "right"]:
        el = OxmlElement(f"w:{side}")
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), "4")
        el.set(qn("w:color"), border_hex)
        tcBorders.append(el)
    tcPr.append(tcBorders)

def add_heading(doc, text, level=1, color="1E3A8A"):
    h = doc.add_heading(text, level=level)
    h.alignment = WD_ALIGN_PARAGRAPH.LEFT
    for run in h.runs:
        run.font.color.rgb = RGBColor.from_string(color)
    return h

def add_para(doc, text, bold=False, italic=False, size=10, color=None, indent=0, space_after=4):
    p = doc.add_paragraph()
    if indent:
        p.paragraph_format.left_indent = Inches(indent * 0.3)
    p.paragraph_format.space_after = Pt(space_after)
    run = p.add_run(text)
    run.bold = bold
    run.italic = italic
    run.font.size = Pt(size)
    if color:
        run.font.color.rgb = RGBColor.from_string(color)
    return p

def add_bullet(doc, text, bold_prefix=None, indent=0.3):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.left_indent = Inches(indent)
    p.paragraph_format.space_after = Pt(2)
    if bold_prefix:
        r1 = p.add_run(bold_prefix)
        r1.bold = True
        r1.font.size = Pt(10)
        r2 = p.add_run(text)
        r2.font.size = Pt(10)
    else:
        r = p.add_run(text)
        r.font.size = Pt(10)
    return p

def add_note(doc, text, emoji="📋"):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.25)
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(8)
    r1 = p.add_run(f"{emoji} NOTE: ")
    r1.bold = True
    r1.font.size = Pt(9.5)
    r1.font.color.rgb = RGBColor(0x92, 0x40, 0x0E)
    r2 = p.add_run(text)
    r2.font.size = Pt(9.5)
    r2.italic = True
    r2.font.color.rgb = RGBColor(0x5C, 0x3A, 0x00)
    return p

def add_ux_behavior(doc, trigger, description):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.25)
    p.paragraph_format.space_after = Pt(4)
    r1 = p.add_run("🖱 UX BEHAVIOR: ")
    r1.bold = True
    r1.font.size = Pt(10)
    r1.font.color.rgb = RGBColor(0x1D, 0x4E, 0xD8)
    r2 = p.add_run(f"{trigger}: ")
    r2.bold = True
    r2.font.size = Pt(10)
    r3 = p.add_run(description)
    r3.font.size = Pt(10)
    return p

def add_field_spec(doc, field_name, formula, day1, post_day1, ux=None):
    """Renders a single field spec block matching the template style."""
    add_para(doc, f"Formula or logic:  {formula}", indent=0.5)
    add_para(doc, f"Day 1 state:  {day1}", indent=0.5)
    add_para(doc, f"Post-Day 1 plan:  {post_day1}", indent=0.5)
    if ux:
        for trigger, desc in ux:
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Inches(0.5)
            p.paragraph_format.space_after = Pt(4)
            r1 = p.add_run("🖱 UX BEHAVIOR: ")
            r1.bold = True
            r1.font.size = Pt(10)
            r1.font.color.rgb = RGBColor(0x1D, 0x4E, 0xD8)
            r2 = p.add_run(f"{trigger}: ")
            r2.bold = True
            r2.font.size = Pt(10)
            r3 = p.add_run(desc)
            r3.font.size = Pt(10)

def add_table(doc, headers, rows, col_widths=None, header_bg="1E3A8A", header_fg="FFFFFF",
              alt_row=True):
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.LEFT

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

    for ri, row in enumerate(rows):
        tr = table.rows[ri + 1]
        bg = "F1F5F9" if (alt_row and ri % 2 == 0) else "FFFFFF"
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
    doc.add_paragraph().paragraph_format.space_after = Pt(6)
    return table

def add_code(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.3)
    p.paragraph_format.space_after = Pt(6)
    run = p.add_run(text)
    run.font.name = "Courier New"
    run.font.size = Pt(8.5)
    run.font.color.rgb = RGBColor(0x1E, 0x29, 0x3B)
    return p

def add_json(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.25)
    p.paragraph_format.space_after = Pt(8)
    run = p.add_run(text)
    run.font.name = "Courier New"
    run.font.size = Pt(8)
    run.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)
    return p

def hr(doc):
    p = doc.add_paragraph("─" * 100)
    p.runs[0].font.size = Pt(7)
    p.runs[0].font.color.rgb = RGBColor(0xCB, 0xD5, 0xE1)
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(2)

# ── Build document ─────────────────────────────────────────────────────────────

doc = Document()
for section in doc.sections:
    section.top_margin    = Cm(2)
    section.bottom_margin = Cm(2)
    section.left_margin   = Cm(2.5)
    section.right_margin  = Cm(2.5)

doc.styles["Normal"].font.name = "Calibri"
doc.styles["Normal"].font.size = Pt(10)

# ── Cover ──────────────────────────────────────────────────────────────────────
t = doc.add_heading("Product Feature Specification", 0)
t.alignment = WD_ALIGN_PARAGRAPH.CENTER
for r in t.runs:
    r.font.color.rgb = RGBColor(0x1E, 0x3A, 0x8A)
doc.add_paragraph()

add_table(doc,
    headers=["Field", "Value"],
    rows=[
        ["Product Name",      "Eris Futures Volume, Open Interest & Settlement Prices"],
        ["Feature Name",      "Options Tab — 2Y / 5Y / 10Y SOFR Swap Futures Options Display"],
        ["Version Number",    "2.0"],
        ["URL",               "/volumeopeninterest  (Options is the 3rd tab)"],
        ["Confidentiality Label", "CONFIDENTIAL — INTERNAL USE ONLY"],
        ["Date",              "April 17, 2026"],
    ],
    col_widths=[2.0, 4.6],
    header_bg="1E3A8A",
    alt_row=False
)

hr(doc)

# ── 1. Purpose & Background ────────────────────────────────────────────────────
add_heading(doc, "1. Purpose & Background")
add_para(doc, "The Eris Futures VOI page currently displays trading activity for two instrument types: "
    "Futures (outrights) and Future Spreads. This document specifies the addition of an Options tab — a "
    "third tab within the same page — that surfaces options volume, open interest, settlement prices, "
    "implied volatility, and delta for three tenors of SOFR Swap Futures options. The core principle for "
    "this release is \"Day 1: additive only — no new pages, no new URL patterns.\" The Options tab extends "
    "the existing VOI page without touching the Futures or Future Spreads tabs.")

add_note(doc,
    "The primary URL for this feature is /volumeopeninterest. The existing ?tradeDate=YYYY-MM-DD query "
    "parameter applies globally to all three tabs. When the Options tab is active and the user changes "
    "the date, option data regenerates for the new trade date.")

hr(doc)

# ── 2. Current State ───────────────────────────────────────────────────────────
add_heading(doc, "2. Current State — How It Works Today")

add_heading(doc, "2.1 Page Layout", 2, "374151")
add_para(doc, "The VOI page consists of the following primary UI components:")
add_bullet(doc, "Date Picker (top right): selects the trade date; updates all three tabs.", "Date Picker:  ")
add_bullet(doc, "Tab Strip: three tabs — Futures, Future Spreads, Options (new).", "Tab Strip:  ")
add_bullet(doc, "Data Table: full-width table below the tabs, content changes per tab.", "Data Table:  ")
add_bullet(doc, "Data Source Note: disclaimer at page bottom.", "Data Source Note:  ")

add_heading(doc, "2.2 Existing Columns — Futures Tab", 2, "374151")
add_table(doc,
    headers=["Column", "Type", "Description", "Example"],
    rows=[
        ["Product / Group",  "String",   "Tenor group label (e.g. 2Y Eris Swap Futures)", "2Y Eris Swap Futures"],
        ["Contract",         "String",   "Individual contract code",                       "YITM26"],
        ["# Trades",         "Integer",  "Number of trades executed",                      "2"],
        ["Volume",           "Integer",  "Total contracts traded",                         "106"],
        ["OI",               "Integer",  "Open interest",                                  "51,769"],
        ["OI Net Chg",       "Signed Int","Change in OI from prior session",               "+320"],
        ["NPV",              "Decimal",  "Net present value per contract",                 "-1,073"],
        ["Par Rate",         "Decimal %","Par rate equivalent",                            "3.559"],
        ["Price",            "Decimal",  "Settlement price",                               "98.9350"],
    ],
    col_widths=[1.4, 0.8, 2.8, 1.6], header_bg="374151"
)

add_heading(doc, "2.3 Existing UX Interactions", 2, "374151")
add_ux_behavior(doc, "Date Selection",
    "User clicks the date input at top right. All three tabs re-fetch/regenerate data for that trade date.")
add_ux_behavior(doc, "Tab Switch",
    "User clicks Futures, Future Spreads, or Options. The table content updates with no page reload.")
add_ux_behavior(doc, "Group Expand/Collapse (Futures tab)",
    "Clicking the +/− toggle on a product group row expands or collapses its individual contracts.")

hr(doc)

# ── 3. Extension Overview ──────────────────────────────────────────────────────
add_heading(doc, "3. Extension Overview")

add_heading(doc, "3.1 What Changes", 2, "374151")
add_bullet(doc, "A new Options tab is added as the third tab (after Future Spreads).")
add_bullet(doc, "A new bilateral table layout is introduced: CALLS | STRIKE | PUTS with 15 columns.")
add_bullet(doc, "New row types: Tenor label row, Expiry/Subtotal row, Underlying details row, Strike row, Show All toggle row, Grand Total row.")
add_bullet(doc, "New columns: # Tr., Volume, OI, Net Chg, Settle, IV%, Delta (mirrored for Calls and Puts) with a central Strike Price column.")
add_bullet(doc, "Column headers (CALLS/STRIKE/PUTS + sub-headers) appear inside each expanded expiry dropdown, not at the global table level.")
add_bullet(doc, "Underlying details (Settlement, Volume, OI) are per-expiry and shown inside the dropdown — because serial month options reference a different underlying future than quarterly options.")
add_bullet(doc, "A vertical scroller per expiry reveals the full strike ladder on demand.")

add_heading(doc, "3.2 What Does NOT Change", 2, "374151")
add_bullet(doc, "The Futures and Future Spreads tabs — behavior, data, and styling are unchanged.")
add_bullet(doc, "The page header, title, date picker, and overall layout.")
add_bullet(doc, "The existing colour scheme: header #E9ECEF, text #57636E, positive #23A223, tab underline #007BFF.")
add_bullet(doc, "The ?tradeDate query parameter behavior.")
add_bullet(doc, "The Montserrat font and 13px base font size.")
add_bullet(doc, "No new pages or URL patterns are introduced.")

hr(doc)

# ── 4. New Row / Component Appearance ─────────────────────────────────────────
add_heading(doc, "4. New Row / Component Appearance")

add_heading(doc, "4.1 Visual Differentiation — Row Colour Coding", 2, "374151")
add_table(doc,
    headers=["Row Type", "Background Colour", "Border", "Always Visible?"],
    rows=[
        ["Tenor label row",          "#FEF3C7 (light amber)",  "Top: 8px #FFFFFF  Bottom: 2px #FDE68A",  "Yes"],
        ["Expiry / totals row",       "#DBEAFE (light blue)",   "Top: 3px #FFFFFF  Bottom: 1px #93C5FD",  "Yes"],
        ["Underlying details row",   "#FEF3C7 (light amber)",  "Top: 1px #FDE68A  Bottom: 2px #FDE68A",  "Only when expiry expanded"],
        ["Column header rows (×2)",  "#E9ECEF (grey)",         "All sides: 1px #DEE2E6",                 "Only when expiry expanded"],
        ["Strike row (OTM)",         "#FFFFFF (white)",         "Bottom: 1px #F3F4F6",                    "Only when expiry expanded"],
        ["Strike row (ATM)",         "#FEF9C3 (yellow)",        "—",                                      "Only when expiry expanded"],
        ["ITM call cells",           "#F3F4F6 (light grey)",   "—",                                      "Only when expiry expanded"],
        ["ITM put cells",            "#F3F4F6 (light grey)",   "—",                                      "Only when expiry expanded"],
        ["ATM strike price cell",    "#FBBF24 (amber)",         "—",                                      "Only when expiry expanded"],
        ["Show All button row",      "#F8FAFC",                 "—",                                      "Only when expiry expanded"],
        ["Grand Total row",          "#F8FAFC",                 "Top: 2px #DEE2E6",                       "Yes (always at bottom)"],
    ],
    col_widths=[1.8, 1.6, 2.4, 1.2], header_bg="374151"
)

add_heading(doc, "4.2 Interactive Elements", 2, "374151")
add_ux_behavior(doc, "Click Expiry Row (+)",
    "Expands the expiry to reveal the underlying details row, column headers, 5 default strike rows, and the Show All button.")
add_ux_behavior(doc, "Click Expiry Row (−)",
    "Collapses the expiry, hiding all strike rows and inline column headers.")
add_ux_behavior(doc, "Show All N Strikes button",
    "Replaces the 5 flat strike rows with a vertical scroller (max-height 380px) containing all N strikes for that expiry.")
add_ux_behavior(doc, "Show Default (5 Strikes) button",
    "Collapses the scroller back to the 5 default strike rows.")
add_ux_behavior(doc, "Strike Row Hover",
    "Row background lightens to #F8FAFC on hover.")

add_heading(doc, "4.3 Full Column / Field Table", 2, "374151")
add_table(doc,
    headers=["Column / Field", "Side", "Value", "Day 1 State", "Notes"],
    rows=[
        ["# Tr.",    "Calls",  "Integer",   "Populated", "Blank if 0"],
        ["Volume",   "Calls",  "Integer",   "Populated", "Blank if 0; comma-formatted"],
        ["OI",       "Calls",  "Integer",   "Populated", "Shows 0 if no OI; comma-formatted"],
        ["Net Chg",  "Calls",  "Signed Int","Populated", "Blank if no OI; green if positive"],
        ["Settle",   "Calls",  "Decimal(3)","Populated", "Blank if no volume or OI"],
        ["IV %",     "Calls",  "Decimal(1)%","Populated","Blank if no volume or OI"],
        ["Delta",    "Calls",  "Decimal(3)","Populated", "Blank if no volume or OI; always (0, 1)"],
        ["Price",    "Strike", "Decimal(3)","Populated", "Always shown; amber cell if ATM"],
        ["Delta",    "Puts",   "Decimal(3)","Populated", "Blank if no activity; always (-1, 0)"],
        ["IV %",     "Puts",   "Decimal(1)%","Populated","Blank if no volume or OI"],
        ["Settle",   "Puts",   "Decimal(3)","Populated", "Blank if no volume or OI"],
        ["Net Chg",  "Puts",   "Signed Int","Populated", "Blank if no OI; green if positive"],
        ["OI",       "Puts",   "Integer",   "Populated", "Shows 0 if no OI"],
        ["Volume",   "Puts",   "Integer",   "Populated", "Blank if 0"],
        ["# Tr.",    "Puts",   "Integer",   "Populated", "Blank if 0"],
        ["Underlying Code",   "Info row","String",  "Populated","Per-expiry (e.g. YITM26 or YITU26)"],
        ["Underlying Settlement","Info row","Decimal(4)","Populated","Per-expiry delivery future price"],
        ["Underlying Volume", "Info row","Integer",  "Populated","Futures volume for delivery contract"],
        ["Underlying OI",     "Info row","Integer",  "Populated","Futures OI for delivery contract"],
        ["Expiry # Trades",   "Expiry row","Integer","Populated","Calls + Puts summed across all strikes"],
        ["Expiry Volume",     "Expiry row","Integer","Populated","Calls + Puts summed"],
        ["Expiry OI",         "Expiry row","Integer","Populated","Calls + Puts summed"],
        ["Expiry Net Chg",    "Expiry row","Signed Int","Populated","Calls + Puts summed"],
        ["Grand Total Trades","Total row","Integer", "Populated","All tenors × all expiries"],
        ["Grand Total Volume","Total row","Integer", "Populated","All tenors × all expiries"],
        ["Grand Total OI",    "Total row","Integer", "Populated","All tenors × all expiries"],
    ],
    col_widths=[1.4, 0.9, 0.9, 0.9, 2.5], header_bg="1E40AF"
)

hr(doc)

# ── 5. Column / Field Behavior ─────────────────────────────────────────────────
add_heading(doc, "5. Column / Field Behavior — Detailed Specification")

add_heading(doc, "5.1  # Tr. (Trades)", 2, "374151")
add_field_spec(doc, "# Trades",
    formula="Count of individual trades at this strike for calls / puts respectively.",
    day1="Populated. Blank (not zero) when no trades occurred.",
    post_day1="Live feed from CME/Eris options API.",
    ux=[("Blank cell", "If value is 0, cell is left empty — not shown as '0'.")])

add_heading(doc, "5.2  Volume", 2, "374151")
add_field_spec(doc, "Volume",
    formula="Total number of option contracts traded at this strike today.",
    day1="Populated. Blank when zero.",
    post_day1="Live feed from CME/Eris options API.",
    ux=[("Format", "Integer with comma separator. e.g. 1,240.")])

add_heading(doc, "5.3  OI (Open Interest)", 2, "374151")
add_field_spec(doc, "OI",
    formula="Total open contracts at this strike (calls / puts).",
    day1="Populated. Shows 0 when no open interest exists.",
    post_day1="Live feed.",
    ux=[("Format", "Integer with comma separator.")])

add_heading(doc, "5.4  Net Chg (OI Net Change)", 2, "374151")
add_field_spec(doc, "Net Chg",
    formula="OI change from prior session. Signed integer.",
    day1="Populated when OI > 0. Blank otherwise.",
    post_day1="Live feed.",
    ux=[("Colour", "Positive values rendered in green (#23A223). Negative in default text colour.")])

add_heading(doc, "5.5  Settle (Settlement Price)", 2, "374151")
add_field_spec(doc, "Settle",
    formula="Black-76 theoretical option price. Formula: exp(-r*T) * (F*N(d1) - K*N(d2)) for calls. "
            "exp(-r*T) * (K*N(-d2) - F*N(-d1)) for puts. See Section 7.3 for full model.",
    day1="Populated when OI > 0 OR Volume > 0. Blank otherwise.",
    post_day1="Replace with live settlement from Eris/CME feed.",
    ux=[("Format", "3 decimal places. e.g. 0.284.")])

add_heading(doc, "5.6  IV % (Implied Volatility)", 2, "374151")
add_field_spec(doc, "IV %",
    formula="Black-76 implied vol with smile adjustment. "
            "iv = base_iv + (0.4 * moneyness²) / max(base_iv * sqrt(T), 0.001) + noise. "
            "See Section 7.3 for parameters.",
    day1="Populated when OI > 0 OR Volume > 0. Blank otherwise.",
    post_day1="Replace with live IV from options feed.",
    ux=[("Format", "1 decimal place + % suffix. e.g. 34.2%.")])

add_heading(doc, "5.7  Delta", 2, "374151")
add_field_spec(doc, "Delta",
    formula="Call delta = exp(-r*T) * N(d1).  Put delta = exp(-r*T) * (N(d1) - 1). "
            "Call delta always in (0, 1). Put delta always in (-1, 0).",
    day1="Populated when OI > 0 OR Volume > 0. Blank otherwise.",
    post_day1="Replace with live Greeks from options feed.",
    ux=[("Format", "3 decimal places. e.g. 0.512 for call, -0.488 for put.")])

add_heading(doc, "5.8  Strike Price (Centre Column)", 2, "374151")
add_field_spec(doc, "Strike Price",
    formula="K = ATM + (k × increment), where k ∈ [−half_range, +half_range]. "
            "ATM = round(F / increment) × increment. F = delivery future settlement price.",
    day1="Always populated for every strike row.",
    post_day1="N/A — derived from underlying price.",
    ux=[("ATM cell", "Strike price cell background = #FBBF24 (amber) for the ATM row."),
        ("Format", "3 decimal places. e.g. 98.875.")])

add_heading(doc, "5.9  Underlying Code", 2, "374151")
add_field_spec(doc, "Underlying Code",
    formula="Per-expiry delivery future code. Determined by delivery convention (see Section 7.2). "
            "e.g. YITM26 for May/Jun 2026 options; YITU26 for Jul/Aug 2026 options.",
    day1="Populated. Shown in the Underlying details row inside each expanded expiry.",
    post_day1="Live — sourced from futures feed.",
    ux=[("Display", "Shown alongside Settlement, Volume, OI on the amber underlying row inside the dropdown.")])

add_heading(doc, "5.10  Expiry Row Totals (# Trades, Volume, OI, Net Chg)", 2, "374151")
add_field_spec(doc, "Expiry Totals",
    formula="All four metrics aggregate CALLS + PUTS across ALL strikes in the expiry. "
            "total_trades = sum(call_trades[i] + put_trades[i]) for all i. Same for Volume, OI, Net Chg.",
    day1="Populated. Shown on the blue expiry row at all times (even when collapsed).",
    post_day1="N/A — formula is permanent.",
    ux=[("Layout", "# Trades | Volume | OI | Net Chg shown in fixed-width columns aligned across all rows.")])

hr(doc)

# ── 6. Detail View ─────────────────────────────────────────────────────────────
add_heading(doc, "6. Detail View / Popup Specification")
add_para(doc,
    "Day 1: No detail popup is implemented. The Show All Strikes scroller (activated by the toggle button "
    "inside each expanded expiry) is the primary drill-down mechanism. All data is displayed inline in "
    "the strike table rows.")
add_para(doc, "Post-Day 1 candidates for a detail popup include:", italic=True)
add_bullet(doc, "Full Greeks panel (Gamma, Theta, Vega) on strike row click.")
add_bullet(doc, "Trade history for a specific strike/expiry.")
add_bullet(doc, "Vol surface heatmap (implied vol % by strike vs expiry month).")

hr(doc)

# ── 7. Data & Calculation Rules ────────────────────────────────────────────────
add_heading(doc, "7. Data & Calculation Rules")

add_heading(doc, "7.1  Underlying Settlement Prices", 2, "374151")
add_para(doc, "Formula:")
add_code(doc,
"# Extracted from futures data (/api/voi/futures) per contract suffix\n"
"for contract in futures_contracts:\n"
"    suffix = re.search(r'([HMUZ])(\\d{2})$', contract.code)  # e.g. 'M26', 'U26'\n"
"    settlement_prices[f'{tenor_code}_{suffix}'] = contract.price\n"
"    settlement_prices[f'{tenor_code}_{suffix}_vol'] = contract.volume\n"
"    settlement_prices[f'{tenor_code}_{suffix}_oi']  = contract.oi")
add_para(doc, "Data Source:  Live scrape of erisfutures.com/volumeopeninterest. "
    "Falls back to hardcoded default_prices dict if scrape fails.")
add_para(doc, "Timing:  On each request to /api/voi/options. Cached for 5 minutes per trade date.")
add_para(doc, "Snapshot vs. Live:  Snapshot (5-minute cache). Day 1 data is simulated using "
    "mock values derived from real contract data.")

add_heading(doc, "7.2  Delivery / Underlying Convention  ★ KEY SPEC ★", 2, "9F1239")
add_para(doc,
    "Options on Eris SOFR Swap Futures deliver into the underlying future of the SAME effective month "
    "(for quarterly expiries) or the NEXT quarterly future (for serial months). This means the "
    "underlying future — and therefore the ATM strike — changes depending on the option expiry month.",
    bold=True)
doc.add_paragraph()
add_table(doc,
    headers=["Option Expiry Type", "Rule", "Example"],
    rows=[
        ["Quarterly  (Mar / Jun / Sep / Dec)", "Delivers into SAME quarter's future",  "Jun 2026 options → YITM26 (Jun future)"],
        ["Serial  (Jan / Feb / Apr / May / Jul / Aug / Oct / Nov)", "Delivers into NEXT quarterly future", "Jul 2026 options → YITU26 (Sep future)"],
    ],
    col_widths=[2.2, 2.0, 2.4], header_bg="9F1239", header_fg="FFFFFF"
)
add_para(doc, "Algorithm:")
add_code(doc,
"QUARTERLY = {3: 'H', 6: 'M', 9: 'U', 12: 'Z'}   # CME month codes\n\n"
"def get_delivery_future(expiry_month, expiry_year):\n"
"    for q in sorted(QUARTERLY):         # iterate [3, 6, 9, 12]\n"
"        if expiry_month <= q:\n"
"            return QUARTERLY[q], str(expiry_year)[-2:], expiry_year\n"
"    return 'H', str(expiry_year+1)[-2:], expiry_year+1  # wraps to Mar next yr\n\n"
"# get_delivery_future(5, 2026) → ('M', '26', 2026) → YITM26\n"
"# get_delivery_future(7, 2026) → ('U', '26', 2026) → YITU26")

add_para(doc, "Current 4-expiry schedule (trade date Apr 17, 2026):")
add_table(doc,
    headers=["Expiry", "Type", "Delivery Future", "2Y", "5Y", "10Y"],
    rows=[
        ["May 2026",  "Serial",    "Jun 2026 (M26)",  "YITM26", "YIWM26", "YIYM26"],
        ["Jun 2026",  "Quarterly", "Jun 2026 (M26)",  "YITM26", "YIWM26", "YIYM26"],
        ["Jul 2026",  "Serial",    "Sep 2026 (U26)",  "YITU26", "YIWU26", "YIYU26"],
        ["Aug 2026",  "Serial",    "Sep 2026 (U26)",  "YITU26", "YIWU26", "YIYU26"],
    ],
    col_widths=[0.9, 1.0, 1.5, 0.9, 0.9, 0.9], header_bg="1E40AF"
)

add_heading(doc, "7.3  Black-76 Option Pricing Model", 2, "374151")
add_para(doc, "Formula:")
add_code(doc,
"# Inputs\n"
"F       = delivery future settlement price (per expiry)\n"
"K       = strike price\n"
"T       = max(DTE / 365.25, 1/365)    # time to expiry in years\n"
"r       = 0.04                         # constant discount rate\n"
"base_iv = {2Y: 0.35, 5Y: 0.32, 10Y: 0.28}\n\n"
"# Volatility smile\n"
"moneyness = (K - F) / F\n"
"smile     = 0.4 * moneyness**2 / max(base_iv * sqrt(T), 0.001)\n"
"iv        = max(base_iv + smile + noise, 0.05)   # noise: ±0.8% per expiry\n\n"
"# Black-76\n"
"d1 = (ln(F/K) + 0.5*iv**2*T) / (iv*sqrt(T))\n"
"d2 = d1 - iv*sqrt(T)\n\n"
"call_price  = exp(-r*T) * (F*N(d1)  - K*N(d2))\n"
"put_price   = exp(-r*T) * (K*N(-d2) - F*N(-d1))\n"
"call_delta  = exp(-r*T) * N(d1)\n"
"put_delta   = exp(-r*T) * (N(d1) - 1)")
add_para(doc, "Data Source:  Calculated server-side in generate_options_data() in server.py.")
add_para(doc, "Timing:  On each API call. Deterministic per trade date (random seed = 42).")
add_para(doc, "Snapshot vs. Live:  Day 1: simulated snapshot. Post-Day 1: replace with live feed data.")

add_heading(doc, "7.4  Strike Generation", 2, "374151")
add_code(doc,
"ATM = round(round(F / increment) * increment, 3)\n\n"
"strikes = []\n"
"for k in range(-half_range, half_range + 1):\n"
"    K = round(ATM + k * increment, 3)\n"
"    strikes.append({ 'strike': K, 'atm_index': k,\n"
"                     'is_atm': k == 0,\n"
"                     'is_default_visible': abs(k) <= 2 })\n\n"
"# Counts:\n"
"#   2Y (YIT):  half_range=25 → 51 strikes\n"
"#   5Y (YIW):  half_range=30 → 61 strikes\n"
"#   10Y (YIY): half_range=25 → 51 strikes")

add_heading(doc, "7.5  Expiry Date Calculation (IMM Rule)", 2, "374151")
add_code(doc,
"def get_imm_wednesday(year, month):\n"
"    first = date(year, month, 1)\n"
"    days_to_wed = (2 - first.weekday()) % 7\n"
"    return first + timedelta(days=days_to_wed + 14)  # 3rd Wednesday\n\n"
"option_expiry = get_imm_wednesday(year, month) - timedelta(days=5)  # − 5 biz days")
add_para(doc, "Data Source:  Calculated from trade date. No external feed needed.")
add_para(doc, "Timing:  At request time.")

add_heading(doc, "7.6  ITM / OTM Classification", 2, "374151")
add_code(doc,
"# atm_index < 0 → strike is BELOW ATM\n"
"#   → Call is ITM  (grey cells on call side)\n"
"#   → Put is OTM   (white cells on put side)\n\n"
"# atm_index = 0 → ATM row\n"
"#   → Full amber background on entire row\n"
"#   → Strike cell = #FBBF24\n\n"
"# atm_index > 0 → strike is ABOVE ATM\n"
"#   → Call is OTM  (white cells on call side)\n"
"#   → Put is ITM   (grey cells on put side)")

add_heading(doc, "7.7  Mock Underlying Data (Day 1 Reference)", 2, "374151")
add_table(doc,
    headers=["Contract", "Code", "Settlement", "Volume", "OI", "Notes"],
    rows=[
        ["2Y Jun 2026",  "YITM26", "98.9225", "106",  "51,769",  "Front month — all volume here"],
        ["2Y Sep 2026",  "YITU26", "98.9963", "52",   "54,240",  "Deferred — OI = 106,009 − 51,769"],
        ["5Y Jun 2026",  "YIWM26", "98.4450", "319",  "87,062",  "Front month"],
        ["5Y Sep 2026",  "YIWU26", "98.4228", "152",  "110,925", "Deferred — OI = 197,987 − 87,062"],
        ["10Y Jun 2026", "YIYM26", "99.1300", "400",  "138,986", "Front month"],
        ["10Y Sep 2026", "YIYU26", "99.0004", "127",  "93,523",  "Deferred — OI = 232,509 − 138,986"],
    ],
    col_widths=[1.1, 1.0, 1.0, 0.8, 0.9, 2.6], header_bg="1E40AF"
)

hr(doc)

# ── 8. Day 1 Scope ─────────────────────────────────────────────────────────────
add_heading(doc, "8. Day 1 Scope — Definitive Field Status Table")
add_table(doc,
    headers=["Field", "Location", "Day 1", "Post-Day 1 Plan"],
    rows=[
        ["Tenor label row",              "Options table",  "✓", "Static — no change needed"],
        ["Expiry # Trades (C+P total)",  "Expiry row",     "✓", "Static formula — permanent"],
        ["Expiry Volume (C+P total)",    "Expiry row",     "✓", "Static formula — permanent"],
        ["Expiry OI (C+P total)",        "Expiry row",     "✓", "Static formula — permanent"],
        ["Expiry Net Chg (C+P total)",   "Expiry row",     "✓", "Static formula — permanent"],
        ["Underlying code (per-expiry)", "Dropdown",       "✓", "Replace with live futures feed"],
        ["Underlying settlement",        "Dropdown",       "✓", "Replace with live futures feed"],
        ["Underlying volume",            "Dropdown",       "✓", "Replace with live futures feed"],
        ["Underlying OI",                "Dropdown",       "✓", "Replace with live futures feed"],
        ["Strike price",                 "Strike row",     "✓", "Permanent — calculated from F"],
        ["Call / Put # Trades",          "Strike row",     "✓", "Replace with live options feed"],
        ["Call / Put Volume",            "Strike row",     "✓", "Replace with live options feed"],
        ["Call / Put OI",                "Strike row",     "✓", "Replace with live options feed"],
        ["Call / Put Net Chg",           "Strike row",     "✓", "Replace with live options feed"],
        ["Call / Put Settlement",        "Strike row",     "✓", "Replace with live options feed"],
        ["Call / Put IV %",              "Strike row",     "✓", "Replace with live options feed"],
        ["Call / Put Delta",             "Strike row",     "✓", "Replace with live options feed"],
        ["Grand Total Trades / Vol / OI","Total row",      "✓", "Static sum formula — permanent"],
        ["Put/Call Ratio",               "—",              "✗", "Post-Day 1: per expiry"],
        ["Gamma / Theta / Vega",         "—",              "✗", "Post-Day 1: detail popup"],
        ["Vol surface heatmap",          "—",              "✗", "Post-Day 1: Strike × Expiry IV"],
        ["Live options API feed",        "—",              "✗", "Post-Day 1: needs CME/Eris creds"],
    ],
    col_widths=[2.2, 1.2, 0.5, 2.7], header_bg="374151"
)

hr(doc)

# ── 9. End-to-End Example ──────────────────────────────────────────────────────
add_heading(doc, "9. End-to-End Example")
add_para(doc,
    "Scenario:  A trader navigates to the VOI page and checks 2Y options for Apr 17, 2026. They want "
    "to see the ATM strike and full strike ladder for the August expiry — which they know delivers into "
    "the September future (YITU26).", bold=True)
doc.add_paragraph()

add_para(doc, "Step 1 — Browser request:", bold=True)
add_code(doc, "GET /api/voi/options?tradeDate=2026-04-17")

add_para(doc, "Step 2 — Backend resolves delivery futures:", bold=True)
add_code(doc,
"# For Aug 2026 expiry (serial month):\n"
"get_delivery_future(8, 2026) → ('U', '26', 2026)\n"
"price_key = 'YIT_U26'\n"
"F         = settlement_prices['YIT_U26']  = 98.9963\n"
"ATM       = round(round(98.9963 / 0.125) * 0.125, 3)  = 99.000\n"
"underlying_code = 'YITU26'")

add_para(doc, "Step 3 — API JSON response (excerpt for 2Y Aug 2026 expiry):", bold=True)
add_json(doc,
'{\n'
'  "name": "2Y Options Aug 2026",\n'
'  "underlying_code": "YITU26",\n'
'  "underlying_settlement": 98.9963,\n'
'  "underlying_volume": 52,\n'
'  "underlying_oi": 54240,\n'
'  "total_trades": 487,  "total_volume": 9740,  "total_oi": 32100,\n'
'  "total_oi_net_chg": "+890",\n'
'  "atm_strike": 99.000,\n'
'  "strikes": [\n'
'    { "strike": 99.000, "is_atm": true, "atm_index": 0, "is_default_visible": true,\n'
'      "calls": { "trades":4, "volume":560, "oi":2100, "oi_net_chg":"+140",\n'
'                 "settlement":0.312, "impl_vol":35.8, "delta":0.508 },\n'
'      "puts":  { "trades":3, "volume":410, "oi":1890, "oi_net_chg":"+110",\n'
'                 "settlement":0.298, "impl_vol":35.8, "delta":-0.492 } },\n'
'    ...\n'
'  ]\n'
'}')

add_para(doc, "Step 4 — UI renders (Options tab, 2Y group, Aug 2026 row):", bold=True)
add_para(doc, "Default (collapsed):", indent=0.5)
add_code(doc,
"[+] 2Y Options Aug 2026   # Trades: 487   Volume: 9,740   OI: 32,100   Net Chg: +890")
add_para(doc, "After clicking + (expanded):", indent=0.5)
add_code(doc,
"Underlying: YITU26  |  Settlement: 98.9963  |  Volume: 52  |  OI: 54,240\n"
"──────────────────────────────────────────────────────────────────────────────────────\n"
"         CALLS          |    STRIKE    |         PUTS\n"
"# Tr  Vol   OI  Chg  Sv  IV%  Δ  | Price  | Δ  IV%  Sv  Chg  OI   Vol  # Tr\n"
"──────────────────────────────────────────────────────────────────────────────────────\n"
" [grey ITM cells]       | 99.250 | [white OTM cells]\n"
" [grey ITM cells]       | 99.125 | [white OTM cells]\n"
" 4   560  2,100 +140 0.312 35.8% 0.508 | 99.000 ← ATM (amber) | -0.492 35.8% 0.298 +110 1,890 410  3\n"
" [white OTM cells]      | 98.875 | [grey ITM cells]\n"
" [white OTM cells]      | 98.750 | [grey ITM cells]\n"
"──────────────────────────────────────────────────────────────────────────────────────\n"
"                    ▼ Show All 51 Strikes")

add_para(doc, "Step 5 — Trader clicks ▼ Show All 51 Strikes:", indent=0.5)
add_code(doc,
"→ 5 flat rows replaced by a vertical scroller (max-height 380px)\n"
"→ All 51 strikes visible: ATM at 99.000, strikes from 95.875 to 102.125\n"
"→ Scrollbar appears on right; column alignment maintained via scrollbar-gutter: stable")

add_para(doc, "Step 6 — Trader clicks ▲ Show Default (5 Strikes):", indent=0.5)
add_code(doc, "→ Scroller replaced by 5 flat rows again.")

hr(doc)

# ── Footer ─────────────────────────────────────────────────────────────────────
footer = doc.add_paragraph()
footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = footer.add_run(
    "Eris Futures — Options Tab Product Spec  |  Version 2.0  |  April 17, 2026  |  "
    "CONFIDENTIAL — INTERNAL USE ONLY")
r.font.size = Pt(8)
r.font.color.rgb = RGBColor(0x9C, 0xA3, 0xAF)

# ── Save ───────────────────────────────────────────────────────────────────────
os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
doc.save(OUTPUT_PATH)
print(f"Saved: {OUTPUT_PATH}")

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
        ["URL",               "https://sofr-options-preview.preview.emergentagent.com"],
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
add_code_block(doc, "GET https://sofr-options-preview.preview.emergentagent.com/api/download/product-spec")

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
