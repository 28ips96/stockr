import yfinance as yf
from app.core.cache import cache_get, cache_set
from app.utils.indicators import compute_signals

# Broad universe for screener
UNIVERSE = [
    "AAPL", "MSFT", "GOOGL", "AMZN", "NVDA", "META", "TSLA", "AMD",
    "NFLX", "INTC", "PYPL", "UBER", "SNAP", "PLTR", "COIN", "SQ",
    "SHOP", "RBLX", "HOOD", "SOFI", "JPM", "BAC", "WFC", "GS",
    "JNJ", "PFE", "ABBV", "MRK", "UNH", "CVS", "XOM", "CVX",
    "DIS", "CMCSA", "T", "VZ", "PG", "KO", "PEP", "WMT",
]


async def get_trending() -> list:
    """Returns a curated trending list (volume + news activity proxy)."""
    cache_key = "trending"
    cached = await cache_get(cache_key)
    if cached:
        return cached

    tickers = ["NVDA", "TSLA", "AAPL", "AMD", "MSFT", "COIN", "PLTR", "META", "GOOGL", "AMZN"]
    result = []

    for ticker in tickers:
        try:
            t = yf.Ticker(ticker)
            info = t.fast_info
            result.append({
                "ticker": ticker,
                "price": round(info.last_price or 0, 2),
                "change_pct": round(
                    ((info.last_price - info.previous_close) / info.previous_close * 100)
                    if info.previous_close else 0, 2
                ),
                "volume": info.last_volume or 0,
            })
        except Exception:
            pass

    await cache_set(cache_key, result, ttl=1800)
    return result


async def run_screener(filters: dict) -> list:
    results = []
    for ticker in UNIVERSE[:20]:  # limit for free tier speed
        try:
            t = yf.Ticker(ticker)
            info = t.info
            price = info.get("currentPrice") or info.get("regularMarketPrice") or 0
            pe = info.get("trailingPE")
            volume = info.get("regularMarketVolume") or 0

            # Apply filters
            if filters.get("min_price") and price < filters["min_price"]:
                continue
            if filters.get("max_price") and price > filters["max_price"]:
                continue
            if filters.get("min_pe") and (not pe or pe < filters["min_pe"]):
                continue
            if filters.get("max_pe") and (not pe or pe > filters["max_pe"]):
                continue
            if filters.get("min_volume") and volume < filters["min_volume"]:
                continue
            if filters.get("sector") and info.get("sector", "").lower() != filters["sector"].lower():
                continue

            # RSI filter
            if filters.get("rsi_oversold") or filters.get("rsi_overbought"):
                t2 = yf.Ticker(ticker)
                df = t2.history(period="3mo", interval="1d")
                bars = [{"close": float(r["Close"])} for _, r in df.iterrows()]
                signals = compute_signals(bars) if len(bars) > 14 else {}
                rsi = signals.get("rsi")
                if filters.get("rsi_oversold") and (not rsi or rsi >= 30):
                    continue
                if filters.get("rsi_overbought") and (not rsi or rsi <= 70):
                    continue

            results.append({
                "ticker": ticker,
                "name": info.get("longName", ticker),
                "price": round(price, 2),
                "pe_ratio": round(pe, 2) if pe else None,
                "sector": info.get("sector"),
                "volume": volume,
            })
        except Exception:
            pass

    return results
