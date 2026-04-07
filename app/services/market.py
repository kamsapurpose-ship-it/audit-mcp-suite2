from __future__ import annotations
from datetime import datetime
import yfinance as yf
from app.config import settings

def _pairs(raw: str) -> list[tuple[str, str]]:
    out = []
    for chunk in raw.split(","):
        if ":" in chunk:
            label, ticker = chunk.split(":", 1)
            out.append((label.strip(), ticker.strip()))
    return out

def _safe_get(obj, key, default=None):
    try:
        if obj is None:
            return default
        if isinstance(obj, dict):
            return obj.get(key, default)
        return getattr(obj, key, default)
    except Exception:
        return default

async def get_stock_quote(ticker: str) -> dict:
    tk = yf.Ticker(ticker)

    try:
        info = tk.fast_info
    except Exception:
        info = None

    try:
        hist = tk.history(period="5d", interval="1d")
        closes = hist["Close"].dropna().tolist() if not hist.empty else []
    except Exception:
        closes = []

    last_close = float(closes[-1]) if closes else None
    prev_close = float(closes[-2]) if len(closes) >= 2 else None
    change = (last_close - prev_close) if last_close is not None and prev_close not in (None, 0) else None
    change_pct = (change / prev_close * 100) if change is not None and prev_close not in (None, 0) else None

    return {
        "ticker": ticker,
        "currency": _safe_get(info, "currency"),
        "exchange": _safe_get(info, "exchange"),
        "last_price": _safe_get(info, "lastPrice", last_close),
        "open": _safe_get(info, "open"),
        "day_high": _safe_get(info, "dayHigh"),
        "day_low": _safe_get(info, "dayLow"),
        "previous_close": _safe_get(info, "previousClose", prev_close),
        "change": change,
        "change_pct": change_pct,
        "market_cap": _safe_get(info, "marketCap"),
        "last_updated": datetime.utcnow().isoformat() + "Z",
    }

async def get_market_snapshot() -> dict:
    return {"indexes": [{**(await get_stock_quote(ticker)), "label": label} for label, ticker in _pairs(settings.default_market_indexes)]}

async def compare_stocks(tickers: list[str]) -> dict:
    return {"items": [await get_stock_quote(t) for t in tickers]}
