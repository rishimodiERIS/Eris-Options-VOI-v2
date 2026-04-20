from fastapi import FastAPI, APIRouter, Query
from fastapi.responses import FileResponse, PlainTextResponse
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os, logging, httpx, random, math, re
from pathlib import Path
from bs4 import BeautifulSoup
from datetime import datetime, timezone, date, timedelta
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field, ConfigDict
import uuid

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

app = FastAPI()
api_router = APIRouter(prefix="/api")

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Simple in-memory cache
_cache: Dict = {}
_cache_times: Dict = {}
CACHE_TTL = 300

def cache_get(key: str):
    if key in _cache:
        age = (datetime.now() - _cache_times[key]).total_seconds()
        if age < CACHE_TTL:
            return _cache[key]
    return None

def cache_set(key: str, value: Any):
    _cache[key] = value
    _cache_times[key] = datetime.now()

# ── Utility ──────────────────────────────────────────────────────────────────

def parse_num(text) -> Optional[int]:
    if not text:
        return None
    t = str(text).strip().replace(',', '').replace('\xa0', '').replace('\u2212', '-')
    negative = t.startswith('-')
    t = t.lstrip('+-')
    try:
        return int(-float(t) if negative else float(t))
    except:
        return None

def parse_float(text) -> Optional[float]:
    if not text:
        return None
    try:
        return float(str(text).strip().replace(',', '').replace('\xa0', ''))
    except:
        return None

def fmt_chg(text) -> Optional[str]:
    if not text:
        return None
    t = str(text).strip().replace('\xa0', '')
    if t in ('', '-', '+'):
        return None
    return t

def normal_pdf(x: float) -> float:
    return math.exp(-0.5 * x * x) / math.sqrt(2 * math.pi)

def black76_greeks(F, K, T, sigma, r=0.04):
    """Return (gamma, vega) for Black-76. Vega per 1.00 change in sigma (i.e., per 100vol-pts)."""
    if T <= 0 or sigma <= 0 or F <= 0 or K <= 0:
        return 0.0, 0.0
    d1 = (math.log(F / K) + 0.5 * sigma ** 2 * T) / (sigma * math.sqrt(T))
    disc = math.exp(-r * T)
    gamma = disc * normal_pdf(d1) / (F * sigma * math.sqrt(T))
    vega  = F * disc * normal_pdf(d1) * math.sqrt(T)  # per 1.00 sigma (divide by 100 for per-%)
    return gamma, vega

def normal_cdf(x: float) -> float:
    return 0.5 * math.erfc(-x / math.sqrt(2))

def black76_delta(F, K, T, sigma, opt='call') -> float:
    if T <= 0 or sigma <= 0 or F <= 0 or K <= 0:
        return (1.0 if F > K else 0.0) if opt == 'call' else (-1.0 if F < K else 0.0)
    d1 = (math.log(F / K) + 0.5 * sigma ** 2 * T) / (sigma * math.sqrt(T))
    return normal_cdf(d1) if opt == 'call' else normal_cdf(d1) - 1.0

def black76_price(F, K, T, sigma, r=0.04, opt='call') -> float:
    if T <= 0:
        return max(F - K, 0) if opt == 'call' else max(K - F, 0)
    d1 = (math.log(F / K) + 0.5 * sigma ** 2 * T) / (sigma * math.sqrt(T))
    d2 = d1 - sigma * math.sqrt(T)
    disc = math.exp(-r * T)
    if opt == 'call':
        return disc * (F * normal_cdf(d1) - K * normal_cdf(d2))
    return disc * (K * normal_cdf(-d2) - F * normal_cdf(-d1))

# ── Scraping ──────────────────────────────────────────────────────────────────

ERIS_URL = "https://www.erisfutures.com/volumeopeninterest"
SCRAPE_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
}
CONTRACT_RE = re.compile(r'^[A-Z]{2,6}\d{2}$')

async def fetch_html(trade_date: str, prefix: str = "YI") -> str:
    url = f"{ERIS_URL}?tradeDate={trade_date}&selectedPrefix={prefix}"
    try:
        async with httpx.AsyncClient(follow_redirects=True, timeout=20.0) as c:
            r = await c.get(url, headers=SCRAPE_HEADERS)
            r.raise_for_status()
            return r.text
    except Exception as e:
        logger.warning(f"Fetch failed {url}: {e}")
        return ""

def find_table_by_content(soup, keywords):
    for tbl in soup.find_all('table'):
        txt = tbl.get_text()
        if all(kw in txt for kw in keywords):
            return tbl
    return None

def parse_futures_table(tbl) -> tuple:
    products, subtotals, current_group = [], {}, None
    for row in tbl.find_all('tr'):
        cells = row.find_all(['td', 'th'])
        if not cells:
            continue
        texts = [c.get_text(strip=True).replace('\u2212', '-').replace('\xa0', '') for c in cells]
        if len(texts) < 2:
            continue
        first = texts[0].strip()
        if not first:
            continue
        # Skip pure header rows
        if first in ('Product', 'Fixed Rate', '#') or (row.find('th') and not row.find('td')):
            continue
        # Group row
        if re.match(r'^[+\-]\s*\d+Y\s+Eris', first):
            expanded = first.startswith('-')
            name = re.sub(r'^[+\-]\s*', '', first)
            current_group = {
                "type": "group", "name": name, "expanded": expanded,
                "code": texts[2] if len(texts) > 2 else "",
                "trades": parse_num(texts[3]) if len(texts) > 3 else None,
                "volume": parse_num(texts[4]) if len(texts) > 4 else None,
                "oi": parse_num(texts[5]) if len(texts) > 5 else None,
                "oi_net_chg": fmt_chg(texts[6]) if len(texts) > 6 else None,
                "contracts": [], "has_more": False,
            }
            products.append(current_group)
        elif 'more' in first.lower() or '\u2026' in first:
            if current_group:
                current_group["has_more"] = True
        elif first in ('Front Months Subtotal', 'Total', 'Front Month Subtotal'):
            subtotals[first] = {
                "label": first,
                "trades": parse_num(texts[3]) if len(texts) > 3 else None,
                "volume": parse_num(texts[4]) if len(texts) > 4 else None,
                "oi": parse_num(texts[5]) if len(texts) > 5 else None,
                "oi_net_chg": fmt_chg(texts[6]) if len(texts) > 6 else None,
            }
        elif current_group is not None and len(texts) >= 3:
            code = texts[2] if len(texts) > 2 else ""
            if CONTRACT_RE.match(code) or 'SOFR' in first or (len(texts) >= 3 and any(c.isdigit() for c in code)):
                current_group["contracts"].append({
                    "type": "contract", "name": texts[0],
                    "fixed_rate": texts[1] if len(texts) > 1 else None,
                    "code": code,
                    "trades": parse_num(texts[3]) if len(texts) > 3 else None,
                    "volume": parse_num(texts[4]) if len(texts) > 4 else None,
                    "oi": parse_num(texts[5]) if len(texts) > 5 else None,
                    "oi_net_chg": fmt_chg(texts[6]) if len(texts) > 6 else None,
                    "npv": parse_num(texts[7]) if len(texts) > 7 else None,
                    "par_rate": parse_float(texts[8]) if len(texts) > 8 else None,
                    "price": parse_float(texts[9]) if len(texts) > 9 else None,
                })
    return products, subtotals

def parse_spreads_table(tbl) -> tuple:
    products, subtotals, current_group = [], {}, None
    if not tbl:
        return [], {}
    for row in tbl.find_all('tr'):
        cells = row.find_all(['td', 'th'])
        if not cells:
            continue
        texts = [c.get_text(strip=True) for c in cells]
        if len(texts) < 2:
            continue
        first = texts[0].strip()
        if not first or (row.find('th') and not row.find('td')):
            continue
        if re.match(r'^[+\-]', first) and ('Spread' in first or 'Eris' in first or 'Curve' in first):
            name = re.sub(r'^[+\-]\s*', '', first)
            current_group = {
                "type": "group", "name": name, "expanded": False,
                "trades": parse_num(texts[5]) if len(texts) > 5 else None,
                "volume": parse_num(texts[6]) if len(texts) > 6 else None,
                "contracts": [], "has_more": False,
            }
            products.append(current_group)
        elif 'more' in first.lower():
            if current_group:
                current_group["has_more"] = True
        elif first in ('Front Months Subtotal', 'Total'):
            subtotals[first] = {"label": first,
                "trades": parse_num(texts[5]) if len(texts) > 5 else None,
                "volume": parse_num(texts[6]) if len(texts) > 6 else None}
        elif current_group and len(texts) >= 5:
            current_group["contracts"].append({
                "type": "contract", "name": texts[0],
                "globex_code": texts[1] if len(texts) > 1 else None,
                "bloomberg": texts[2] if len(texts) > 2 else None,
                "ratio_leg1": texts[3] if len(texts) > 3 else None,
                "ratio_leg2": texts[4] if len(texts) > 4 else None,
                "trades": parse_num(texts[5]) if len(texts) > 5 else None,
                "volume": parse_num(texts[6]) if len(texts) > 6 else None,
                "leg1_price": parse_float(texts[7]) if len(texts) > 7 else None,
                "leg2_price": parse_float(texts[8]) if len(texts) > 8 else None,
                "spread_bp": parse_float(texts[9]) if len(texts) > 9 else None,
            })
    return products, subtotals

# ── Mock Data ─────────────────────────────────────────────────────────────────

def mock_futures():
    return [
        {"type":"group","name":"1Y Eris Swap Futures","expanded":False,"code":"YIA","trades":None,"volume":None,"oi":5848,"oi_net_chg":None,"has_more":False,"contracts":[
            {"type":"contract","name":"1Y Sep 2026-2027 SOFR","fixed_rate":"3.000","code":"YIAU26","trades":None,"volume":None,"oi":None,"oi_net_chg":None,"npv":-597,"par_rate":3.620,"price":99.4053},
            {"type":"contract","name":"1Y Jun 2026-2027 SOFR","fixed_rate":"3.000","code":"YIAM26","trades":None,"volume":None,"oi":1871,"oi_net_chg":None,"npv":-649,"par_rate":3.668,"price":99.3562},
        ]},
        {"type":"group","name":"2Y Eris Swap Futures","expanded":False,"code":"YIT","trades":2,"volume":106,"oi":106009,"oi_net_chg":"+35","has_more":True,"contracts":[
            {"type":"contract","name":"2Y Sep 2026-2028 SOFR","fixed_rate":"3.000","code":"YITU26","trades":2,"volume":52,"oi":54240,"oi_net_chg":None,"npv":-1007,"par_rate":3.530,"price":98.9963},
            {"type":"contract","name":"2Y Jun 2026-2028 SOFR","fixed_rate":"3.000","code":"YITM26","trades":2,"volume":106,"oi":51769,"oi_net_chg":"+35","npv":-1086,"par_rate":3.566,"price":98.9225},
        ]},
        {"type":"group","name":"3Y Eris Swap Futures","expanded":False,"code":"YIC","trades":1,"volume":250,"oi":94859,"oi_net_chg":"-14","has_more":True,"contracts":[
            {"type":"contract","name":"3Y Sep 2026-2029 SOFR","fixed_rate":"3.250","code":"YICU26","trades":None,"volume":None,"oi":None,"oi_net_chg":None,"npv":-766,"par_rate":3.524,"price":99.2368},
            {"type":"contract","name":"3Y Jun 2026-2029 SOFR","fixed_rate":"3.250","code":"YICM26","trades":1,"volume":250,"oi":29476,"oi_net_chg":"-14","npv":-815,"par_rate":3.539,"price":99.1900},
        ]},
        {"type":"group","name":"4Y Eris Swap Futures","expanded":False,"code":"YID","trades":None,"volume":None,"oi":7383,"oi_net_chg":None,"has_more":False,"contracts":[
            {"type":"contract","name":"4Y Sep 2026-2030 SOFR","fixed_rate":"3.250","code":"YIDU26","trades":None,"volume":None,"oi":None,"oi_net_chg":None,"npv":-1110,"par_rate":3.553,"price":98.8942},
            {"type":"contract","name":"4Y Jun 2026-2030 SOFR","fixed_rate":"3.250","code":"YIDM26","trades":None,"volume":None,"oi":2874,"oi_net_chg":None,"npv":-1129,"par_rate":3.556,"price":98.8800},
        ]},
        {"type":"group","name":"5Y Eris Swap Futures","expanded":False,"code":"YIW","trades":3,"volume":319,"oi":197987,"oi_net_chg":"-200","has_more":True,"contracts":[
            {"type":"contract","name":"5Y Sep 2026-2031 SOFR","fixed_rate":"3.250","code":"YIWU26","trades":3,"volume":152,"oi":110925,"oi_net_chg":None,"npv":-1583,"par_rate":3.602,"price":98.4228},
            {"type":"contract","name":"5Y Jun 2026-2031 SOFR","fixed_rate":"3.250","code":"YIWM26","trades":3,"volume":319,"oi":87062,"oi_net_chg":"+19","npv":-1569,"par_rate":3.596,"price":98.4450},
        ]},
        {"type":"group","name":"7Y Eris Swap Futures","expanded":False,"code":"YIB","trades":None,"volume":None,"oi":36979,"oi_net_chg":"-29","has_more":False,"contracts":[
            {"type":"contract","name":"7Y Sep 2026-2033 SOFR","fixed_rate":"3.500","code":"YIBU26","trades":None,"volume":None,"oi":None,"oi_net_chg":None,"npv":-1318,"par_rate":3.717,"price":98.6869},
            {"type":"contract","name":"7Y Jun 2026-2033 SOFR","fixed_rate":"3.500","code":"YIBM26","trades":None,"volume":None,"oi":5938,"oi_net_chg":"-29","npv":-1251,"par_rate":3.704,"price":98.7600},
        ]},
        {"type":"group","name":"10Y Eris Swap Futures","expanded":False,"code":"YIY","trades":1,"volume":400,"oi":232509,"oi_net_chg":"+1,619","has_more":True,"contracts":[
            {"type":"contract","name":"10Y Sep 2026-2036 SOFR","fixed_rate":"3.750","code":"YIYU26","trades":2,"volume":127,"oi":93523,"oi_net_chg":None,"npv":-1003,"par_rate":3.873,"price":99.0004},
            {"type":"contract","name":"10Y Jun 2026-2036 SOFR","fixed_rate":"3.750","code":"YIYM26","trades":1,"volume":400,"oi":138986,"oi_net_chg":"+1,619","npv":-877,"par_rate":3.856,"price":99.1300},
        ]},
        {"type":"group","name":"12Y Eris Swap Futures","expanded":False,"code":"YII","trades":None,"volume":None,"oi":None,"oi_net_chg":None,"has_more":False,"contracts":[
            {"type":"contract","name":"12Y Sep 2026-2038 SOFR","fixed_rate":"3.750","code":"YIIU26","trades":None,"volume":None,"oi":None,"oi_net_chg":None,"npv":-2063,"par_rate":3.968,"price":97.9443},
            {"type":"contract","name":"12Y Jun 2026-2038 SOFR","fixed_rate":"3.750","code":"YIIM26","trades":None,"volume":None,"oi":None,"oi_net_chg":None,"npv":-1919,"par_rate":3.951,"price":98.1006},
        ]},
        {"type":"group","name":"15Y Eris Swap Futures","expanded":False,"code":"YIL","trades":None,"volume":None,"oi":6957,"oi_net_chg":None,"has_more":False,"contracts":[
            {"type":"contract","name":"15Y Sep 2026-2041 SOFR","fixed_rate":"4.000","code":"YILU26","trades":None,"volume":None,"oi":None,"oi_net_chg":None,"npv":-891,"par_rate":4.080,"price":99.1122},
            {"type":"contract","name":"15Y Jun 2026-2041 SOFR","fixed_rate":"4.000","code":"YILM26","trades":None,"volume":None,"oi":5157,"oi_net_chg":None,"npv":-730,"par_rate":4.065,"price":99.2749},
        ]},
        {"type":"group","name":"20Y Eris Swap Futures","expanded":False,"code":"YIO","trades":None,"volume":None,"oi":None,"oi_net_chg":None,"has_more":False,"contracts":[
            {"type":"contract","name":"20Y Sep 2026-2046 SOFR","fixed_rate":"4.000","code":"YIOU26","trades":None,"volume":None,"oi":None,"oi_net_chg":None,"npv":-2297,"par_rate":4.170,"price":97.7103},
            {"type":"contract","name":"20Y Jun 2026-2046 SOFR","fixed_rate":"4.000","code":"YIOM26","trades":None,"volume":None,"oi":None,"oi_net_chg":None,"npv":-2183,"par_rate":4.160,"price":97.8394},
        ]},
        {"type":"group","name":"30Y Eris Swap Futures","expanded":False,"code":"YIE","trades":None,"volume":None,"oi":2120,"oi_net_chg":None,"has_more":False,"contracts":[
            {"type":"contract","name":"30Y Sep 2026-2056 SOFR","fixed_rate":"4.000","code":"YIEU26","trades":None,"volume":None,"oi":None,"oi_net_chg":None,"npv":-2405,"par_rate":4.142,"price":97.6016},
            {"type":"contract","name":"30Y Jun 2026-2056 SOFR","fixed_rate":"4.000","code":"YIEM26","trades":None,"volume":None,"oi":None,"oi_net_chg":None,"npv":-2365,"par_rate":4.138,"price":97.6600},
        ]},
    ]

def mock_futures_subtotals():
    return {
        "Front Months Subtotal": {"label":"Front Months Subtotal","trades":7,"volume":1075,"oi":323133,"oi_net_chg":"+1,630"},
        "Total": {"label":"Total","trades":7,"volume":1075,"oi":690651,"oi_net_chg":"+1,411"},
    }

def mock_spreads():
    groups = [
        {"type":"group","name":"2Y Eris/Treasury Swap Spread","expanded":False,"trades":None,"volume":None,"has_more":False,"contracts":[
            {"type":"contract","name":"2Y Eris/Tsy Swap Spread Jun 2026","globex_code":"EYT 01-01 M26-M6","bloomberg":"N/A","ratio_leg1":"YIT (+1)","ratio_leg2":"TU (-1)","trades":None,"volume":None,"leg1_price":98.9225,"leg2_price":106.0156,"spread_bp":-43.2},
            {"type":"contract","name":"2Y Eris/Tsy Swap Spread Sep 2026","globex_code":"EYT 01-01 U26-U6","bloomberg":"N/A","ratio_leg1":"YIT (+1)","ratio_leg2":"TU (-1)","trades":2,"volume":50,"leg1_price":98.9963,"leg2_price":106.0234,"spread_bp":-45.8},
        ]},
        {"type":"group","name":"5Y Eris/Treasury Swap Spread","expanded":False,"trades":1,"volume":25,"has_more":False,"contracts":[
            {"type":"contract","name":"5Y Eris/Tsy Swap Spread Jun 2026","globex_code":"EYW 01-01 M26-M6","bloomberg":"N/A","ratio_leg1":"YIW (+1)","ratio_leg2":"FV (-1)","trades":None,"volume":None,"leg1_price":98.4450,"leg2_price":109.3281,"spread_bp":-38.5},
            {"type":"contract","name":"5Y Eris/Tsy Swap Spread Sep 2026","globex_code":"EYW 01-01 U26-U6","bloomberg":"N/A","ratio_leg1":"YIW (+1)","ratio_leg2":"FV (-1)","trades":1,"volume":25,"leg1_price":98.4228,"leg2_price":109.3594,"spread_bp":-40.1},
        ]},
        {"type":"group","name":"10Y Eris/Treasury Swap Spread","expanded":False,"trades":None,"volume":None,"has_more":False,"contracts":[
            {"type":"contract","name":"10Y Eris/Tsy Swap Spread Jun 2026","globex_code":"EYY 01-01 M26-M6","bloomberg":"N/A","ratio_leg1":"YIY (+1)","ratio_leg2":"TY (-1)","trades":None,"volume":None,"leg1_price":99.1300,"leg2_price":108.5781,"spread_bp":-22.4},
            {"type":"contract","name":"10Y Eris/Tsy Swap Spread Sep 2026","globex_code":"EYY 01-01 U26-U6","bloomberg":"N/A","ratio_leg1":"YIY (+1)","ratio_leg2":"TY (-1)","trades":None,"volume":None,"leg1_price":99.0004,"leg2_price":108.6094,"spread_bp":-24.8},
        ]},
        {"type":"group","name":"30Y Eris/Treasury Swap Spread","expanded":False,"trades":None,"volume":None,"has_more":False,"contracts":[
            {"type":"contract","name":"30Y Eris/Tsy Swap Spread Jun 2026","globex_code":"EYE 01-01 M26-M6","bloomberg":"N/A","ratio_leg1":"YIE (+1)","ratio_leg2":"US (-1)","trades":None,"volume":None,"leg1_price":97.6600,"leg2_price":97.1875,"spread_bp":47.3},
        ]},
        {"type":"group","name":"2Y/5Y Eris Curve Spread","expanded":False,"trades":None,"volume":None,"has_more":False,"contracts":[
            {"type":"contract","name":"2Y/5Y Eris Curve Spread Jun 2026","globex_code":"YITW 01-01 M26","bloomberg":"N/A","ratio_leg1":"YIT (+1)","ratio_leg2":"YIW (-1)","trades":None,"volume":None,"leg1_price":98.9225,"leg2_price":98.4450,"spread_bp":47.8},
            {"type":"contract","name":"2Y/5Y Eris Curve Spread Sep 2026","globex_code":"YITW 01-01 U26","bloomberg":"N/A","ratio_leg1":"YIT (+1)","ratio_leg2":"YIW (-1)","trades":None,"volume":None,"leg1_price":98.9963,"leg2_price":98.4228,"spread_bp":57.3},
        ]},
        {"type":"group","name":"5Y/10Y Eris Curve Spread","expanded":False,"trades":None,"volume":None,"has_more":False,"contracts":[
            {"type":"contract","name":"5Y/10Y Eris Curve Spread Jun 2026","globex_code":"YIWY 01-01 M26","bloomberg":"N/A","ratio_leg1":"YIW (+1)","ratio_leg2":"YIY (-1)","trades":None,"volume":None,"leg1_price":98.4450,"leg2_price":99.1300,"spread_bp":-68.5},
        ]},
    ]
    subtotals = {
        "Front Months Subtotal": {"label":"Front Months Subtotal","trades":3,"volume":75},
        "Total": {"label":"Total","trades":3,"volume":75},
    }
    return groups, subtotals

# ── Options Mock Data ─────────────────────────────────────────────────────────

MONTH_NAMES = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]

# CME quarterly month codes (March=H, June=M, September=U, December=Z)
CME_MONTH_CODES = {3: 'H', 6: 'M', 9: 'U', 12: 'Z'}
CME_MONTH_NAMES = {'H': 'Mar', 'M': 'Jun', 'U': 'Sep', 'Z': 'Dec'}

# Full CME month codes (for option expiry month, incl. serials)
CME_ALL_MONTH_CODES = {1:'F',2:'G',3:'H',4:'J',5:'K',6:'M',7:'N',8:'Q',9:'U',10:'V',11:'X',12:'Z'}

def fmt_chg_num(n: int) -> str:
    """Return signed, comma-formatted change string like '+1,234' or '-56'."""
    if n is None:
        return ""
    if n >= 0:
        return f"+{n:,}"
    return f"-{abs(n):,}"

def get_delivery_future(expiry_month: int, expiry_year: int):
    """
    Quarterly expiries deliver into same-month future.
    Serial months deliver into the NEXT quarterly future.
    Returns (cme_code, year_2digit, delivery_year).
    """
    for q_month in sorted(CME_MONTH_CODES):
        if expiry_month <= q_month:
            return CME_MONTH_CODES[q_month], str(expiry_year)[-2:], expiry_year
    # Past December — wraps to March of next year
    next_year = expiry_year + 1
    return 'H', str(next_year)[-2:], next_year

TENOR_SPECS = {
    "2Y": {
        "code": "YIT", "label": "2Y Eris SOFR Swap", "increment": 0.125,
        "base_iv": 0.35, "half_range": 25, "tenor_years": 2,
        "dv01": 20.0,   # $ per bp per contract (approx)
        "default_price": 98.9225,
        "default_prices": {"H": 98.9500, "M": 98.9225, "U": 98.9963, "Z": 98.9200},
    },
    "5Y": {
        "code": "YIW", "label": "5Y Eris SOFR Swap", "increment": 0.250,
        "base_iv": 0.32, "half_range": 30, "tenor_years": 5,
        "dv01": 48.0,
        "default_price": 98.4450,
        "default_prices": {"H": 98.4200, "M": 98.4450, "U": 98.4228, "Z": 98.4000},
    },
    "10Y": {
        "code": "YIY", "label": "10Y Eris SOFR Swap", "increment": 0.500,
        "base_iv": 0.28, "half_range": 25, "tenor_years": 10,
        "dv01": 95.0,
        "default_price": 99.1300,
        "default_prices": {"H": 99.0800, "M": 99.1300, "U": 99.0004, "Z": 98.9500},
    },
}

def get_imm_wednesday(year, month) -> date:
    first = date(year, month, 1)
    days_to_wed = (2 - first.weekday()) % 7
    return first + timedelta(days=days_to_wed + 14)

def get_upcoming_expiries(trade_date_str: str, n: int = 4):
    try:
        td = datetime.strptime(trade_date_str, "%Y-%m-%d").date()
    except:
        td = date.today()
    expiries, year, month = [], td.year, td.month
    while len(expiries) < n:
        exp = get_imm_wednesday(year, month) - timedelta(days=5)
        if exp >= td:
            expiries.append({
                "name": f"{MONTH_NAMES[month-1]} {year}",
                "date": exp,
                "T": max((exp - td).days / 365.25, 1/365),
                "dte": (exp - td).days,
            })
        month += 1
        if month > 12:
            month, year = 1, year + 1
    return expiries

def gen_strike_data(F, K, T, iv_base, rng, itc_root="", dv01=20.0):
    moneyness = (K - F) / F
    smile = 0.4 * moneyness**2 / max(iv_base * math.sqrt(T), 0.001)
    iv = max(iv_base + smile + rng.uniform(-0.008, 0.008), 0.05)

    c_delta = black76_delta(F, K, T, iv, 'call')
    p_delta = black76_delta(F, K, T, iv, 'put')
    c_price = max(black76_price(F, K, T, iv, 0.04, 'call'), 0.0005)
    p_price = max(black76_price(F, K, T, iv, 0.04, 'put'), 0.0005)
    gamma, vega = black76_greeks(F, K, T, iv, 0.04)

    # bid/ask spreads — scale with price but floor at a realistic tick
    def ba(price, scale):
        half = max(price * scale, 0.002)
        return round(max(price - half, 0.0005), 4), round(price + half, 4), round(2 * half, 4)
    c_bid, c_ask, c_spread = ba(c_price, 0.015 + rng.uniform(0, 0.01))
    p_bid, p_ask, p_spread = ba(p_price, 0.015 + rng.uniform(0, 0.01))

    # OTM BP: |K - F| * 1000 / DV01  (only shown on OTM side)
    c_otm_bp = round(max(K - F, 0) * 1000 / dv01, 1)  # call OTM when K > F
    p_otm_bp = round(max(F - K, 0) * 1000 / dv01, 1)  # put  OTM when F > K

    atm_dist = abs(K - F) / max(iv * F * math.sqrt(T), 0.001)
    activity = math.exp(-0.5 * atm_dist**2)

    def rv(scale=300): v = int(rng.randint(0, scale) * activity); return v if v >= 5 else (0 if rng.random() < 0.5 else v)

    c_vol, p_vol = rv(600), rv(600)
    c_trades = rng.randint(0, 8) if c_vol > 0 else 0
    p_trades = rng.randint(0, 8) if p_vol > 0 else 0
    c_oi = int(rng.randint(50, 4000) * activity) if activity > 0.04 else 0
    p_oi = int(rng.randint(50, 4000) * activity) if activity > 0.04 else 0
    c_chg = int(c_oi * rng.uniform(-0.12, 0.22)) if c_oi else 0
    p_chg = int(p_oi * rng.uniform(-0.12, 0.22)) if p_oi else 0

    # ITC code: "{ROOT} {C|P}{strike*1000 as 5-digit int}"  e.g. "YITN6 P97250"
    k_int = int(round(K * 1000))
    c_itc = f"{itc_root} C{k_int:05d}" if itc_root else ""
    p_itc = f"{itc_root} P{k_int:05d}" if itc_root else ""
    # Bloomberg code: "{ROOT}{C|P} {strike}"   e.g. "YITG6P 87.75"
    k_bbg = f"{K:.3f}".rstrip("0").rstrip(".")
    c_bbg = f"{itc_root}C {k_bbg}" if itc_root else ""
    p_bbg = f"{itc_root}P {k_bbg}" if itc_root else ""

    return {
        "calls": {"trades":c_trades,"volume":c_vol,"oi":c_oi,
                  "oi_net_chg":fmt_chg_num(c_chg) if c_oi else "",
                  "settlement":round(c_price,3),"impl_vol":round(iv*100,2),"delta":round(c_delta,3),
                  "gamma":round(gamma,4),"vega":round(vega,4),
                  "bid":c_bid,"ask":c_ask,"theo":round(c_price,4),"spread":c_spread,
                  "otm_bp":c_otm_bp,
                  "itc_code":c_itc,"bbg_code":c_bbg},
        "puts":  {"trades":p_trades,"volume":p_vol,"oi":p_oi,
                  "oi_net_chg":fmt_chg_num(p_chg) if p_oi else "",
                  "settlement":round(p_price,3),"impl_vol":round(iv*100,2),"delta":round(p_delta,3),
                  "gamma":round(gamma,4),"vega":round(vega,4),
                  "bid":p_bid,"ask":p_ask,"theo":round(p_price,4),"spread":p_spread,
                  "otm_bp":p_otm_bp,
                  "itc_code":p_itc,"bbg_code":p_bbg},
    }

def generate_options_data(trade_date: str, settlement_prices: Dict = None) -> Dict:
    rng = random.Random(42)
    products = []
    sp = settlement_prices or {}

    for tenor_key, spec in TENOR_SPECS.items():
        expiries_meta = get_upcoming_expiries(trade_date, 4)
        tenor_years = spec["tenor_years"]

        tenor_data = {
            "type": "underlying", "tenor": tenor_key,
            "label": f"Options on {spec['label']} Futures",
            "product_code": spec["code"],
            "expiries": [],
        }

        hr = spec["half_range"]
        for ei, exp in enumerate(expiries_meta):
            T = exp["T"]
            exp_date = exp["date"]

            # ── Delivery future per contract spec ─────────────────────────────
            # Quarterly months deliver into same-month future.
            # Serial months deliver into the NEXT quarterly future.
            cme_code, yr_2d, fut_year = get_delivery_future(exp_date.month, exp_date.year)
            suffix = f"{cme_code}{yr_2d}"                               # e.g. "M26", "U26"
            price_key = f"{spec['code']}_{suffix}"                      # e.g. "YIT_M26"

            F = sp.get(price_key, spec["default_prices"].get(cme_code, spec["default_price"]))
            underlying_code = f"{spec['code']}{suffix}"                 # e.g. "YITM26", "YITU26"
            fut_month_name = CME_MONTH_NAMES[cme_code]
            fut_end_year = fut_year + tenor_years
            underlying_name = f"{tenor_key} {fut_month_name} {fut_year}-{fut_end_year} SOFR"
            underlying_vol = sp.get(f"{price_key}_vol")
            underlying_oi  = sp.get(f"{price_key}_oi")

            inc = spec["increment"]
            atm = round(round(F / inc) * inc, 3)

            # ── ITC root for this expiry: product_code + option_month_code + year_digit ─
            opt_month_code = CME_ALL_MONTH_CODES[exp_date.month]
            year_digit = str(exp_date.year)[-1]  # e.g. 2026 -> '6'
            itc_root = f"{spec['code']}{opt_month_code}{year_digit}"  # e.g. YITK6

            base_iv = spec["base_iv"] * (1 - 0.02 * ei) + rng.uniform(-0.008, 0.008)
            strikes = []
            for k in range(-hr, hr + 1):
                K = round(atm + k * inc, 3)
                sd = gen_strike_data(F, K, T, base_iv, rng, itc_root=itc_root, dv01=spec["dv01"])
                strikes.append({"strike": K, "is_atm": k == 0, "atm_index": k,
                                 "is_default_visible": abs(k) <= 2, **sd})

            def pn(x):
                try: return int(str(x).replace('+', '').replace(',', ''))
                except: return 0

            tc  = sum(s["calls"]["trades"] for s in strikes)
            tp  = sum(s["puts"]["trades"]  for s in strikes)
            vc  = sum(s["calls"]["volume"] for s in strikes)
            vp  = sum(s["puts"]["volume"]  for s in strikes)
            oc  = sum(s["calls"]["oi"]     for s in strikes)
            op_ = sum(s["puts"]["oi"]      for s in strikes)
            nc  = sum(pn(s["calls"]["oi_net_chg"]) for s in strikes)
            np_ = sum(pn(s["puts"]["oi_net_chg"])  for s in strikes)
            tot_nc = nc + np_

            tenor_data["expiries"].append({
                "name":                 f"{tenor_key} {exp['name']} - {itc_root}",
                "itc_root":             itc_root,
                "expiry_date":          exp_date.isoformat(),
                "dte":                  exp["dte"],
                # ── Per-expiry underlying (changes for serial months) ──
                "underlying_code":      underlying_code,
                "underlying_name":      underlying_name,
                "underlying_settlement": F,
                "underlying_volume":    underlying_vol,
                "underlying_oi":        underlying_oi,
                # ── Aggregated totals ──
                "total_trades":         tc + tp,
                "total_volume":         vc + vp,
                "total_oi":             oc + op_,
                "total_oi_net_chg":     fmt_chg_num(tot_nc),
                "call_total_trades": tc, "call_total_volume": vc, "call_total_oi": oc,
                "put_total_trades":  tp, "put_total_volume":  vp, "put_total_oi":  op_,
                "atm_strike":           atm,
                "strikes":              strikes,
            })

        products.append(tenor_data)
    return {"products": products, "trade_date": trade_date}

# ── API Endpoints ─────────────────────────────────────────────────────────────

@api_router.get("/voi/futures")
async def get_futures(tradeDate: str = Query(default=None)):
    if not tradeDate:
        tradeDate = date.today().isoformat()
    ck = f"fut_{tradeDate}"
    cached = cache_get(ck)
    if cached:
        return cached
    try:
        html = await fetch_html(tradeDate)
        if html:
            soup = BeautifulSoup(html, 'lxml')
            tbl = find_table_by_content(soup, ['SOFR', 'Eris Swap'])
            if tbl:
                products, subtotals = parse_futures_table(tbl)
                if products:
                    result = {"products":products,"subtotals":subtotals,"trade_date":tradeDate,"source":"live"}
                    cache_set(ck, result)
                    return result
    except Exception as e:
        logger.warning(f"Futures scrape failed: {e}")
    result = {"products":mock_futures(),"subtotals":mock_futures_subtotals(),"trade_date":tradeDate,"source":"mock"}
    cache_set(ck, result)
    return result

@api_router.get("/voi/spreads")
async def get_spreads(tradeDate: str = Query(default=None)):
    if not tradeDate:
        tradeDate = date.today().isoformat()
    ck = f"spd_{tradeDate}"
    cached = cache_get(ck)
    if cached:
        return cached
    try:
        html = await fetch_html(tradeDate)
        if html:
            soup = BeautifulSoup(html, 'lxml')
            tbl = find_table_by_content(soup, ['Globex', 'Bloomberg'])
            if tbl:
                products, subtotals = parse_spreads_table(tbl)
                if products:
                    result = {"products":products,"subtotals":subtotals,"trade_date":tradeDate,"source":"live"}
                    cache_set(ck, result)
                    return result
    except Exception as e:
        logger.warning(f"Spreads scrape failed: {e}")
    mock_g, mock_s = mock_spreads()
    result = {"products":mock_g,"subtotals":mock_s,"trade_date":tradeDate,"source":"mock"}
    cache_set(ck, result)
    return result

@api_router.get("/voi/options")
async def get_options(tradeDate: str = Query(default=None)):
    if not tradeDate:
        tradeDate = date.today().isoformat()
    ck = f"opt_{tradeDate}"
    cached = cache_get(ck)
    if cached:
        return cached
    settlement_prices = {}
    try:
        fut = await get_futures(tradeDate)
        for p in fut.get("products", []):
            code = p.get("code", "")
            for c in p.get("contracts", []):
                if not c.get("price"):
                    continue
                ccode = c.get("code", "")
                # Extract CME suffix e.g. M26, U26, H27, Z26
                import re as _re
                m = _re.search(r'([HMUZ])(\d{2})$', ccode)
                if m:
                    suffix = f"{m.group(1)}{m.group(2)}"          # e.g. "M26"
                    key = f"{code}_{suffix}"                       # e.g. "YIT_M26"
                    settlement_prices[key] = c["price"]
                    if c.get("volume"): settlement_prices[f"{key}_vol"] = c["volume"]
                    if c.get("oi"):     settlement_prices[f"{key}_oi"]  = c["oi"]
    except:
        pass
    result = generate_options_data(tradeDate, settlement_prices)
    cache_set(ck, result)
    return result

@api_router.get("/download/product-spec")
async def download_product_spec():
    spec_path = Path(__file__).parent.parent / "memory" / "OPTIONS_TAB_PRODUCT_SPEC.md"
    if spec_path.exists():
        return FileResponse(
            path=str(spec_path),
            media_type="text/markdown",
            filename="Eris_Options_Tab_Product_Spec_v1.0.md",
            headers={"Content-Disposition": "attachment; filename=Eris_Options_Tab_Product_Spec_v1.0.md"}
        )
    return PlainTextResponse("Spec file not found", status_code=404)

@api_router.get("/download/product-spec-word")
async def download_product_spec_word():
    docx_path = Path(__file__).parent.parent / "memory" / "Eris_Options_Tab_Product_Spec_v2.0.docx"
    if docx_path.exists():
        return FileResponse(
            path=str(docx_path),
            media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            filename="Eris_Options_Tab_Product_Spec_v2.0.docx",
            headers={"Content-Disposition": "attachment; filename=Eris_Options_Tab_Product_Spec_v2.0.docx"}
        )
    return PlainTextResponse("Word doc not found", status_code=404)

# ── Legacy endpoints ──────────────────────────────────────────────────────────

class StatusCheck(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    client_name: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class StatusCheckCreate(BaseModel):
    client_name: str

@api_router.get("/")
async def root():
    return {"message": "Eris VOI API"}

@api_router.post("/status")
async def create_status(inp: StatusCheckCreate):
    obj = StatusCheck(**inp.model_dump())
    doc = obj.model_dump()
    doc['timestamp'] = doc['timestamp'].isoformat()
    await db.status_checks.insert_one(doc)
    return obj

app.include_router(api_router)
app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
