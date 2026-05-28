import httpx
import time
from app.core.config import settings
from app.core.cache import cache_get, cache_set

BASE_URL = "https://finnhub.io/api/v1"


async def get_news(ticker: str) -> list:
    cache_key = f"news:{ticker}"
    cached = await cache_get(cache_key)
    if cached:
        return cached

    if not settings.finnhub_api_key:
        return []

    today = time.strftime("%Y-%m-%d")
    from_date = time.strftime("%Y-%m-%d", time.localtime(time.time() - 7 * 86400))

    async with httpx.AsyncClient() as client:
        resp = await client.get(
            f"{BASE_URL}/company-news",
            params={
                "symbol": ticker,
                "from": from_date,
                "to": today,
                "token": settings.finnhub_api_key,
            },
            timeout=10,
        )
        items = resp.json() if resp.status_code == 200 else []

    news = []
    for item in items[:10]:
        score = _simple_sentiment(item.get("headline", ""))
        news.append({
            "headline": item.get("headline", ""),
            "url": item.get("url", ""),
            "source": item.get("source", ""),
            "published_at": item.get("datetime", 0),
            "sentiment": "positive" if score > 0.1 else "negative" if score < -0.1 else "neutral",
            "sentiment_score": score,
        })

    await cache_set(cache_key, news, ttl=1800)  # 30 min
    return news


async def search_symbols(query: str) -> list:
    if not settings.finnhub_api_key:
        return []

    async with httpx.AsyncClient() as client:
        resp = await client.get(
            f"{BASE_URL}/search",
            params={"q": query, "token": settings.finnhub_api_key},
            timeout=10,
        )
        data = resp.json() if resp.status_code == 200 else {}

    results = []
    for item in data.get("result", [])[:10]:
        results.append({
            "ticker": item.get("symbol", ""),
            "name": item.get("description", ""),
            "exchange": item.get("primaryExchange", ""),
            "type": item.get("type", ""),
        })
    return results


def _simple_sentiment(text: str) -> float:
    positive_words = ["surge", "soar", "beat", "record", "growth", "profit", "rise", "gain", "bullish", "upgrade"]
    negative_words = ["crash", "fall", "miss", "loss", "decline", "drop", "cut", "bearish", "downgrade", "lawsuit"]
    text_lower = text.lower()
    score = sum(0.2 for w in positive_words if w in text_lower)
    score -= sum(0.2 for w in negative_words if w in text_lower)
    return round(max(-1.0, min(1.0, score)), 2)
