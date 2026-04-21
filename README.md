# Eris-Options-VOI-v2

Production-grade replica of **erisfutures.com/volumeopeninterest** with an integrated **Options tab** for 2Y / 5Y / 10Y Eris SOFR Swap Futures options — including Black-76 pricing, real CME delivery conventions, and a pixel-aligned click-rolldown detail panel.

> **Full product spec → [PRODUCT_SPEC.md](./PRODUCT_SPEC.md)**

## Screenshots

Preview: `https://sofr-options-preview.preview.emergentagent.com`

## Stack

- **Frontend**: React 19, Montserrat, custom CSS (no UI lib for tables)
- **Backend**: FastAPI + httpx scraper + BeautifulSoup parser
- **Pricing**: In-house Black-76 (Python) with smile adjustment and deterministic mock seed
- **Persistence**: MongoDB (status-check only — no user data)

## Features at a glance

| Tab              | Source       | Highlights                                     |
|------------------|--------------|------------------------------------------------|
| Futures          | Live scrape  | 11 product groups, 5-min cache, mock fallback  |
| Future Spreads   | Live scrape  | Eris/Treasury + Curve spreads                  |
| **Options**      | Black-76     | 2Y/5Y/10Y, 51/61/51 strikes, click-rolldown    |

## Options Tab Highlights

- **Quarterly-vs-serial delivery** logic (Jul/Aug → next-quarterly future)
- **Per-strike click-rolldown** with Details / Price / Greeks sections for both CALL and PUT
- **OTM BP** metric: `|K − F| × 1000 / DV01`
- **ITC** codes: `YITK6 P98625`   **Bloomberg** codes: `YITK6P 98.625`
- Full CME month-code convention (F G H J K M N Q U V X Z)

## Quick Start

```bash
# Backend
cd backend && pip install -r requirements.txt
# Fill backend/.env  →  MONGO_URL, DB_NAME, CORS_ORIGINS
uvicorn server:app --reload --port 8001

# Frontend
cd frontend && yarn install
# Fill frontend/.env  →  REACT_APP_BACKEND_URL
yarn start
```

## API

```
GET /api/voi/futures?tradeDate=YYYY-MM-DD
GET /api/voi/spreads?tradeDate=YYYY-MM-DD
GET /api/voi/options?tradeDate=YYYY-MM-DD
GET /api/download/product-spec           # Markdown
GET /api/download/product-spec-word      # Word (.docx)
```

See [PRODUCT_SPEC.md](./PRODUCT_SPEC.md) for full schema, UI color tokens, DV01 table, and testing checklist.

## License

Private project — all rights reserved.
