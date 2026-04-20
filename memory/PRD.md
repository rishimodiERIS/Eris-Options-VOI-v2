# Eris Futures VOI + Options Demo - PRD

## Problem Statement
Build a working demo replicating erisfutures.com/volumeopeninterest, adding a new "Options" tab alongside the existing Futures and Future Spreads tabs.

## Architecture
- **Backend**: FastAPI (Python) on port 8001
  - `/api/voi/futures` - Futures/Outrights data (mock, mirrors live Apr 16, 2026 data)
  - `/api/voi/spreads` - Future Spreads data (mock, Eris/Treasury and curve spreads)
  - `/api/voi/options` - Options data (simulated via Black-76 model, ATM from live settlement prices)
  - 5-minute in-memory cache per date
- **Frontend**: React on port 3000
  - Montserrat font, matches erisfutures.com styling exactly
  - Three tabs: Futures, Future Spreads, Options
  - Date picker with URL parameter (?tradeDate)

## User Personas
- Eris Futures traders and market participants
- Institutional options traders for 2Y, 5Y, 10Y SOFR swap futures options

## Core Requirements (Static)
1. Tab renamed: Outrights → Futures, Spreads → Future Spreads
2. New Options tab with bilateral Calls|Strike|Puts layout
3. Options for 2Y, 5Y, 10Y Eris SOFR Swap Futures
4. Default 5 strikes shown with ATM at midpoint (based on yesterday's settlement)
5. Remaining strikes in vertical scroller per expiry
6. Orange underlying rows (centered, full-width) 
7. Blue expiry subtotal rows with expand/collapse toggle
8. Per-strike columns (post Apr 20, 2026 redesign):
   - Calls: Trades | Volume | Open Int | OI Chg ‖ Settle | BP OTM | Delta
   - Strike (clickable, dark-blue)
   - Puts:  Delta | BP OTM | Settle ‖ Trades | Volume | Open Int | OI Chg
   - Dark vertical divider between activity & pricing groups on each side
9. Clicking a strike opens a dark-grey rolldown with 3 sections per side (CALL & PUT):
   - Details: Bbg Code, ITC Code
   - Price: Bid, Ask, Theo, Bid-Ask Spread
   - Greeks: Delta, Gamma, Vega
   Clicking another strike auto-closes the previous one.

## What's Been Implemented (Apr 16, 2026)

## Changelog — Apr 20, 2026 (UX redesign pass #2)
- ✅ Column headers: `# of Trades → Trades`, `OI → Open Int`, `Net Chg → OI Chg` everywhere
- ✅ Removed IV%, added BP OTM (basis points out-of-the-money, OTM side only)
- ✅ Orange banner: "Eris SOFR Futures" → "Eris options"
- ✅ Blue expiry row label appends ITC root: `"2Y May 2026 - YITK6"`
- ✅ Puts column order mirrors calls structure (Delta, BP OTM, Settle ‖ Trades, Volume, Open Int, OI Chg) — no more left/right mirroring
- ✅ Dark vertical divider between activity & pricing sections (right border on OI Chg in calls, right border on Settle in puts)
- ✅ All volume & OI-change numbers comma-formatted (incl. per-strike `oi_net_chg`)
- ✅ Strike price is now clickable (dark-blue bold, hover amber, active amber+orange border)
- ✅ Click rolldown panel (dark grey bg) shows CALL & PUT sub-panels each with Details / Price / Greeks
- ✅ Backend adds per-call/put fields: `bid`, `ask`, `theo`, `spread`, `gamma`, `vega`, `bp_otm`, `itc_code`, `bbg_code`
- ✅ Backend adds per-expiry `itc_root` (product_code + month_code + year_digit)

- ✅ Futures tab: 11 product groups (1Y-30Y), expand/collapse, (more...), Front Months Subtotal + Total
- ✅ Future Spreads tab: Eris/Treasury spreads, Eris curve spreads, all columns
- ✅ Options tab: Orange underlying rows, blue expiry rows, bilateral strike layout
- ✅ ATM centered (based on settlement price), ATM highlighted in amber
- ✅ Strike scroller (130px height = ~5 rows), auto-scrolled to ATM±2 on expand
- ✅ CALLS (blue) | STRIKE (amber) | PUTS (green) color-coded headers
- ✅ Grand totals row at bottom
- ✅ Date picker with URL param support
- ✅ Montserrat font, matches erisfutures.com color scheme

## Known Limitations
- Live scraping returns 403 Forbidden (erisfutures.com blocks server-side requests)
- All 3 tabs use mock data based on actual Apr 16, 2026 crawled data
- Options data is simulated (Black-76 model), not actual market data

## Option Contract Specs
- 2Y (YIT): increment 0.125, ATM = 98.875 (based on YITM26 settlement 98.9225)
- 5Y (YIW): increment 0.250, ATM = 98.500 (based on YIWM26 settlement 98.4450)
- 10Y (YIY): increment 0.500, ATM = 99.000 (based on YIYM26 settlement 99.1300)
- 4 monthly expiries per tenor (upcoming from trade date)
- European exercise, Call = Fixed Rate Receiver, Put = Fixed Rate Payer

## Prioritized Backlog
- P0: Live data integration (need to bypass 403, possibly via browser-side proxy or API key)
- P1: Real options market data (CME Direct API or similar)
- P1: More complete contract data (all tenors for options, not just 2Y/5Y/10Y)
- P2: Dark/light theme toggle
- P2: Export to CSV/Excel
- P2: Historical date navigation (prev/next day)

## Next Tasks
1. Investigate options for live data (API key from Eris, or client-side CORS proxy)
2. Add real options data when available
3. Add 12Y, 15Y, 20Y options if market develops

## Iteration 2 — Bug Fixes (Apr 16, 2026)
- ✅ Column alignment fixed (single table, colgroup with fixed widths)
- ✅ Color scheme updated to match erisfutures.com exactly (#e9ecef header, #57636e text, #23a223 positive, #007bff tab underline)
- ✅ Options tab: 5 default strikes auto-expanded on page load, ATM at center
- ✅ ITM grey: call-side grey below ATM, put-side grey above ATM
- ✅ "Show All X Strikes" / "Show Less" toggle button per expiry
- ✅ DTE day badges removed
- ✅ Expiry rows: combined calls+puts totals (# Trades, Volume, OI, Net Chg)

## Iteration 3 — Contract Spec Strike Counts (Apr 16, 2026)
- ✅ Fixed backend generate_options_data to use `half_range` from TENOR_SPECS instead of hardcoded `range(-5, 6)`
- ✅ 2Y (YIT): 51 strikes per expiry (half_range=25)
- ✅ 5Y (YIW): 61 strikes per expiry (half_range=30)
- ✅ 10Y (YIY): 51 strikes per expiry (half_range=25)
- ✅ All 5 default visible strikes correct (abs(k)<=2)
- ✅ Scroller max-height increased from 165px to 380px for better usability
- ✅ scrollbar-gutter: stable added to prevent column misalignment when scrollbar appears
- ✅ 100% test pass rate (iteration_3.json)
