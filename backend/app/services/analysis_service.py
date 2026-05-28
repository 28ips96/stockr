from app.services.yfinance_service import get_history, get_fundamentals
from app.utils.indicators import compute_signals
from app.core.cache import cache_get, cache_set


async def get_full_analysis(ticker: str) -> dict:
    cache_key = f"analysis:{ticker}"
    cached = await cache_get(cache_key)
    if cached:
        return cached

    bars = await get_history(ticker, period="1y", interval="1d")
    fundamentals = await get_fundamentals(ticker)
    signals = compute_signals(bars)

    result = {
        "ticker": ticker.upper(),
        "technicals": signals,
        "fundamentals": fundamentals,
    }

    await cache_set(cache_key, result, ttl=1800)
    return result
