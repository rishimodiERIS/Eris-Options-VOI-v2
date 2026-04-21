# Eris SOFR Futures — VOI + Options Tab
## Product Specification v2.0

---

### 1. Overview

A production-grade replica of **erisfutures.com/volumeopeninterest** extended with a fully-featured **Options tab** covering 2Y, 5Y, and 10Y Eris SOFR Swap Futures options. The Futures and Spreads tabs pull live data from the Eris public site (with mock fallback). The Options tab is powered by an in-memory Black-76 pricing engine anchored to live futures settlement prices.

**Live preview (fork):** `https://sofr-options-preview.preview.emergentagent.com`

### 2. Architecture

```
/app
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
│   │       ├── VolumeOIPage.jsx    # Tab shell & date-picker, per-tab data loader
│   │       ├── FuturesTable.jsx    # Futures outrights table
│   │       ├── SpreadsTable.jsx    # Future spreads table
│   │       └── OptionsTable.jsx    # Options tab (orange/blue/green zones, rolldown)
│   ├── .env                    # REACT_APP_BACKEND_URL
│   └── package.json
│
└── memory/
    ├── PRD.md
    ├── OPTIONS_TAB_PRODUCT_SPEC.md
    └── Eris_Options_Tab_Product_Spec_v2.0.docx
```

**Stack:** React + FastAPI + MongoDB (status-check only — no user-facing persistence required). Supervisor manages both services with hot-reload enabled.

### 3. Product Requirements

#### 3.1 Futures Tab
- 11 product groups (1Y → 30Y), each expandable with contract rows (Jun / Sep quarterly)
- Columns: Product, Fixed Rate, Contract Code, # of Trades, Volume, Open Interest, Net Chg, NPV, Par Rate (%), Price
- Front Months Subtotal + Total rows
- Live-scraped from erisfutures.com with 5-minute in-memory cache; mock data fallback on network failure

#### 3.2 Future Spreads Tab
- Eris/Treasury spreads (2Y, 5Y, 10Y, 30Y) + Eris Curve spreads (2Y/5Y, 5Y/10Y)
- Columns: Spread Name, Globex, Bloomberg, Ratio Leg 1, Ratio Leg 2, # of Trades, Volume, Leg 1 Price, Leg 2 Price, Spread (bp)

#### 3.3 Options Tab
- Covers tenors **2Y / 5Y / 10Y** Eris SOFR Swap Futures options
- Strike counts per contract spec: **2Y = 51, 5Y = 61, 10Y = 51**
- Strike increments: 2Y = 0.125, 5Y = 0.250, 10Y = 0.500
- **Delivery convention** (CME-compliant):
  - Quarterly months (Mar/Jun/Sep/Dec) deliver into the same-month future
  - Serial months (Jul, Aug, etc.) deliver into the **next** quarterly future (e.g., Jul 2026 option → Sep 2026 future / U26)
- Default view: all expiries collapsed; click `+` to expand
- Expanded expiry shows: underlying details, CALLS/STRIKE/PUTS headers, and 5 default strikes (ATM ± 2)
- Toggle to show all strikes in a vertical scroller (51 / 61 / 51 depending on tenor)
- ATM strike highlighted in amber; ITM call/put cells shaded grey

### 4. API Endpoints

| Method | Path                              | Purpose                                 |
|--------|-----------------------------------|-----------------------------------------|
| GET    | `/api/voi/futures?tradeDate=YYYY-MM-DD` | Futures outrights (live scrape + mock)  |
| GET    | `/api/voi/spreads?tradeDate=YYYY-MM-DD` | Future spreads                          |
| GET    | `/api/voi/options?tradeDate=YYYY-MM-DD` | Options data (Black-76, ATM from live futures) |
| GET    | `/api/download/product-spec`      | Markdown spec download                  |
| GET    | `/api/download/product-spec-word` | Word (.docx) spec download              |

All routes prefixed with `/api` per Kubernetes ingress convention. 5-minute cache keyed by `trade_date`.

### 5. Data Models

#### 5.1 Options Response Schema
```jsonc
{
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
          "underlying_code": "YITM26",      // next-quarterly for serial months
          "underlying_name": "2Y Jun 2026-2028 SOFR",
          "underlying_settlement": 98.9225,
          "underlying_volume": 106,
          "underlying_oi": 51769,
          "total_trades": 409,
          "total_volume": 31635,
          "total_oi": 192013,
          "total_oi_net_chg": "+10,216",
          "atm_strike": 98.875,
          "strikes": [
            {
              "strike": 98.875,
              "is_atm": true,
              "atm_index": 0,
              "is_default_visible": true,
              "calls": { /* see below */ },
              "puts":  { /* see below */ }
            }
          ]
        }
      ]
    }
  ],
  "trade_date": "2026-04-20"
}
```

#### 5.2 Per-Side Strike Object (calls/puts)
| Field           | Type     | Description                                       |
|-----------------|----------|---------------------------------------------------|
| `trades`        | int      | # trades today                                    |
| `volume`        | int      | Today's volume                                    |
| `oi`            | int      | Open interest                                     |
| `oi_net_chg`    | string   | Comma-formatted signed change, e.g. `"+1,619"`   |
| `settlement`    | float    | Settlement price (3dp)                            |
| `impl_vol`      | float    | Implied volatility %                              |
| `delta`         | float    | Black-76 delta (3dp)                              |
| `gamma`         | float    | Black-76 gamma (4dp)                              |
| `vega`          | float    | Black-76 vega (4dp, per 1.00 sigma)               |
| `bid`/`ask`     | float    | Market bid/ask (4dp)                              |
| `theo`          | float    | Theoretical price (4dp)                           |
| `spread`        | float    | Bid-ask spread (4dp)                              |
| `otm_bp`        | float    | `\|K - F\| × 1000 / DV01` (OTM side only)         |
| `itc_code`      | string   | `{ROOT} {C|P}{strike*1000 as 5-digit int}` — e.g. `YITK6 P98625` |
| `bbg_code`      | string   | `{ROOT}{C|P} {strike}` — e.g. `YITK6P 98.625`     |

### 6. Pricing Engine (Black-76)

All per-strike quantities are derived from a deterministic Black-76 generator seeded at 42 for reproducible mock data:

```python
def black76_price(F, K, T, sigma, r=0.04, opt='call'):
    d1 = (ln(F/K) + 0.5 σ² T) / (σ √T)
    d2 = d1 - σ √T
    disc = e^(-rT)
    call = disc · (F·N(d1) - K·N(d2))
    put  = disc · (K·N(-d2) - F·N(-d1))
```

**Smile**: `σ = σ_atm + 0.4 · m² / (σ_atm · √T)` where `m = (K-F)/F`
**ATM anchor**: `F` is pulled from the live futures scrape for the matching delivery contract, fallback to static `default_prices` per tenor/quarterly code.
**Mock volume & OI**: scaled by Gaussian activity factor `exp(-½ · z²)` where `z = (K-F) / (σ·F·√T)` — realistic liquidity concentration near ATM.

**DV01 per tenor** (used for OTM BP formula):
| Tenor | DV01 ($ per bp per contract) |
|-------|-----------------------------|
| 2Y    | 20                          |
| 5Y    | 48                          |
| 10Y   | 95                          |

### 7. UI / UX

#### 7.1 Column Layout (Options Tab)
Fixed-width grid totaling 15 columns:

| #  | Col       | Width | Section       |
|----|-----------|-------|---------------|
| 1  | Trades    | 54    | CALLS (activity) |
| 2  | Volume    | 72    | CALLS           |
| 3  | Open Int  | 78    | CALLS           |
| 4  | OI Chg    | 72    | CALLS (divider→)|
| 5  | Settle    | 70    | CALLS (pricing) |
| 6  | OTM BP    | 58    | CALLS           |
| 7  | Delta     | 54    | CALLS           |
| 8  | **Strike**| 82    | STRIKE (amber)  |
| 9  | Delta     | 54    | PUTS (pricing)  |
| 10 | OTM BP    | 58    | PUTS            |
| 11 | Settle    | 70    | PUTS (divider→) |
| 12 | Trades    | 54    | PUTS (activity) |
| 13 | Volume    | 72    | PUTS            |
| 14 | Open Int  | 78    | PUTS            |
| 15 | OI Chg    | 72    | PUTS            |

**Key conventions:**
- Call and Put column orderings are **parallel, not mirrored**
- Thick dark vertical border (`#334155`, 3px) divides activity columns from pricing columns on both sides
- All data and headers center-aligned
- All numeric fields comma-formatted

#### 7.2 Section Color Scheme
| Zone          | Background | Text      | Border      |
|---------------|------------|-----------|-------------|
| CALLS header  | `#dbeafe`  | `#1e40af` | `#93c5fd`   |
| STRIKE header | `#fef3c7`  | `#92400e` | `#fcd34d`   |
| PUTS header   | `#dcfce7`  | `#166534` | `#86efac`   |
| Tenor banner  | `#fef3c7`  | `#78350f` | `#fde68a`   |
| Expiry row    | `#dbeafe`  | `#1e3a8a` | `#93c5fd`   |
| ATM row       | `#fef9c3`  | —         | —           |
| ATM strike    | `#fbbf24`  | `#1a1a1a` | —           |
| ITM cells     | `#f3f4f6`  | `#6b7280` | —           |

#### 7.3 Strike Rolldown
Clicking any strike price (rendered in dark-blue bold `#1e3a8a`) opens an inline detail panel spanning the parent table's colgroup (7 | 1 | 7):

- **Rolldown frame background**: very light blue `#eff6ff`
- **CALL panel** (7 cols): light-blue banner matching `.calls-header`; contains three sections — Details / Price / Greeks
- **STRIKE chip** (1 col): compact amber pill showing the strike value
- **PUT panel** (7 cols): light-green banner matching `.puts-header`; same three-section layout
- **Interaction**: opening a new strike auto-closes the previously opened one (single-active state per expiry)
- Panel body uses a 3-column grid with `1.55fr / 1fr / 1fr` so Details section (longest labels) has room without overflowing

**Section contents:**
| Section | Fields                                       |
|---------|----------------------------------------------|
| Details | Bbg Code, ITC Code                           |
| Price   | Bid, Ask, Theo, Bid-Ask Spread               |
| Greeks  | Delta, Gamma, Vega                           |

### 8. Code Formats

**ITC (Eris market data)**: `YITK6 P98625`
- `YIT` = product code (2Y: YIT, 5Y: YIW, 10Y: YIY)
- `K`   = option expiry month code (CME: F G H J K M N Q U V X Z)
- `6`   = year digit (2026 → "6")
- `P`/`C` = put/call
- `98625` = strike × 1000, zero-padded to 5 digits

**Bloomberg**: `YITK6P 98.625`
- Same root prefix + `C`/`P`
- Space, then decimal strike

### 9. Setup & Run

**Backend:**
```bash
cd /app/backend
pip install -r requirements.txt
# .env: MONGO_URL, DB_NAME, CORS_ORIGINS
supervisorctl restart backend
```

**Frontend:**
```bash
cd /app/frontend
yarn install
# .env: REACT_APP_BACKEND_URL
supervisorctl restart frontend
```

Access at `http://localhost:3000` (or `REACT_APP_BACKEND_URL` in prod).

### 10. Testing Checklist

- [ ] All three tabs load without error
- [ ] Options tab: tenor banners show "2Y/5Y/10Y Eris options — {code}"
- [ ] Expiry rows show `{tenor} {month} {year} - {ITC_ROOT}` e.g. "2Y May 2026 - YITK6"
- [ ] Strike counts: 51 / 61 / 51 per tenor
- [ ] Quarterly options (Jun) map to same-month futures; serial (Jul/Aug) map to next quarterly (U26)
- [ ] All columns center-aligned; OI Chg comma-formatted with signed `+` / `-`
- [ ] Dark divider between OI Chg and Settle (calls); between Settle and Trades (puts)
- [ ] Strike click opens rolldown; clicking another closes previous
- [ ] CALL panel aligns with CALLS header; PUT panel aligns with PUTS header
- [ ] Bid / Ask / Theo / Bid-Ask Spread values align on same x-position
- [ ] Word-doc download endpoint serves valid `.docx`

### 11. Future Enhancements (Backlog)

- **P1** Vol Surface heatmap (implied vol % by strike × expiry) beneath each tenor
- **P2** Live options data feed (CME Direct / Eris Exchange API) to replace Black-76 mock
- **P2** Keyboard navigation: `↑` / `↓` step active strike, `Esc` to close rolldown
- **P2** Copy-to-clipboard icons on ITC / Bbg codes in rolldown
- **P3** Refactor `OptionsTable.jsx` into `<ExpiryRow>`, `<StrikeRow>`, `<StrikeDetailRow>` subcomponents
- **P3** Persistent user preferences (date, expanded expiries) via localStorage

### 12. Changelog

**Apr 20, 2026 — Rolldown Redesign (Passes 2–5)**
- Column rename pass: `# Trades → Trades`, `OI → Open Int`, `Net Chg → OI Chg`
- IV column replaced with **OTM BP** using formula `|K−F| × 1000 / DV01`
- Puts reordered to match call-side pattern (Delta, OTM BP, Settle ‖ Trades, Volume, Open Int, OI Chg)
- Dark vertical divider between activity & pricing groups
- Orange banner text: "Eris SOFR Futures" → "Eris options"
- Expiry label format: `{tenor} {month} {year} - {ITC_ROOT}`
- All volume & OI-change numbers comma-formatted
- Strike prices now clickable (dark-blue bold) with rolldown panel
- Rolldown: 3 colSpan cells (7|1|7) aligning perfectly with CALLS/STRIKE/PUTS
- Light-blue rolldown frame with white inner panels
- CALL/PUT banner colors match main-header scheme
- Bbg code format: `YITK6P 98.625`; ITC format: `YITK6 P98625`
- `.detail-k` widened to 96px so `Bid-Ask Spread` value aligns with Bid/Ask/Theo
- Details section widened to 1.55fr so Bbg/ITC codes don't overlap Price

**Apr 16, 2026 — Options Tab Initial Build**
- Mock Black-76 engine, 51/61/51 strike counts per tenor
- Quarterly vs serial delivery logic
- Nested-table alignment with fixed flex widths
- Downloadable `.docx` product spec via python-docx
