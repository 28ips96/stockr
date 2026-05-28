import time
import anthropic
from app.core.config import settings
from app.core.cache import cache_get, cache_set


async def get_ai_analysis(ticker: str, quote: dict, technicals: dict, fundamentals: dict, news: list) -> dict:
    cache_key = f"ai:{ticker}"
    cached = await cache_get(cache_key)
    if cached:
        return cached

    if not settings.anthropic_api_key:
        return _fallback_analysis(ticker)

    headlines = "\n".join([f"- {n['headline']}" for n in news[:5]]) or "No recent news"

    prompt = f"""You are a stock analyst. Analyze {ticker} based on this data:

PRICE & FUNDAMENTALS:
- Price: ${quote.get('price', 'N/A')}
- Change: {quote.get('change_pct', 'N/A')}% today
- P/E Ratio: {fundamentals.get('pe_ratio', 'N/A')}
- EPS: {fundamentals.get('eps', 'N/A')}
- Revenue Growth: {fundamentals.get('revenue_growth', 'N/A')}
- Profit Margin: {fundamentals.get('profit_margin', 'N/A')}
- Sector: {fundamentals.get('sector', 'N/A')}

TECHNICAL SIGNALS:
- RSI (14): {technicals.get('rsi', 'N/A')} → {technicals.get('rsi_signal', 'N/A')}
- MACD: {technicals.get('macd', 'N/A')}
- Trend (SMA50/200): {technicals.get('trend', 'N/A')}
- 52-week high: ${quote.get('week_52_high', 'N/A')} | low: ${quote.get('week_52_low', 'N/A')}

RECENT NEWS:
{headlines}

Respond in exactly this JSON format (no markdown, pure JSON):
{{
  "thesis": "2-3 sentence overall thesis",
  "bull_case": "1-2 sentence bull case",
  "bear_case": "1-2 sentence bear case",
  "risks": "1-2 sentence key risks",
  "sentiment": "Bullish" or "Bearish" or "Neutral"
}}"""

    client = anthropic.Anthropic(api_key=settings.anthropic_api_key)
    message = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=512,
        messages=[{"role": "user", "content": prompt}],
    )

    import json
    text = message.content[0].text.strip()
    parsed = json.loads(text)

    result = {
        "ticker": ticker.upper(),
        **parsed,
        "generated_at": int(time.time()),
    }

    await cache_set(cache_key, result, ttl=86400)  # cache 24hrs
    return result


def _fallback_analysis(ticker: str) -> dict:
    return {
        "ticker": ticker,
        "thesis": "AI analysis unavailable — set ANTHROPIC_API_KEY to enable.",
        "bull_case": "N/A",
        "bear_case": "N/A",
        "risks": "N/A",
        "sentiment": "Neutral",
        "generated_at": int(time.time()),
    }
