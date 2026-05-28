import yfinance as yf
import pandas as pd
from typing import Optional
from app.core.cache import cache_get, cache_set


async def get_quote(ticker: str) -> Optional[dict]:
    cache_key = f"quote:{ticker}"
    cached = await cache_get(cache_key)
    if cached:
        return cached

    t = yf.Ticker(ticker)
    info = t.fast_info
    full_info = t.info

    data = {
        "ticker": ticker.upper(),
        "name": full_info.get("longName") or full_info.get("shortName", ticker),
        "price": info.last_price or 0,
        "change": round((info.last_price or 0) - (info.previous_close or 0), 2),
        "change_pct": round(
            ((info.last_price - info.previous_close) / info.previous_close * 100)
            if info.previous_close
            else 0,
            2,
        ),
        "volume": info.last_volume or 0,
        "market_cap": info.market_cap,
        "pe_ratio": full_info.get("trailingPE"),
        "week_52_high": info.year_high,
        "week_52_low": info.year_low,
    }

    await cache_set(cache_key, data, ttl=900)  # 15 min
    return data


async def get_history(ticker: str, period: str = "6mo", interval: str = "1d") -> list:
    cache_key = f"history:{ticker}:{period}:{interval}"
    cached = await cache_get(cache_key)
    if cached:
        return cached

    t = yf.Ticker(ticker)
    df = t.history(period=period, interval=interval)
    df = df.reset_index()

    bars = []
    for _, row in df.iterrows():
        bars.append({
            "timestamp": int(row["Date"].timestamp() * 1000),
            "open": round(float(row["Open"]), 2),
            "high": round(float(row["High"]), 2),
            "low": round(float(row["Low"]), 2),
            "close": round(float(row["Close"]), 2),
            "volume": int(row["Volume"]),
        })

    await cache_set(cache_key, bars, ttl=900)
    return bars


async def get_fundamentals(ticker: str) -> dict:
    cache_key = f"fundamentals:{ticker}"
    cached = await cache_get(cache_key)
    if cached:
        return cached

    t = yf.Ticker(ticker)
    info = t.info

    data = {
        "revenue": info.get("totalRevenue"),
        "revenue_growth": info.get("revenueGrowth"),
        "eps": info.get("trailingEps"),
        "pe_ratio": info.get("trailingPE"),
        "pb_ratio": info.get("priceToBook"),
        "debt_to_equity": info.get("debtToEquity"),
        "profit_margin": info.get("profitMargins"),
        "sector": info.get("sector"),
        "industry": info.get("industry"),
    }

    await cache_set(cache_key, data, ttl=3600)  # 1 hr
    return data


async def get_movers() -> dict:
    cache_key = "movers:daily"
    cached = await cache_get(cache_key)
    if cached:
        return cached

    tickers = [
        "AAPL", "MSFT", "GOOGL", "AMZN", "NVDA", "META", "TSLA", "AMD",
        "NFLX", "INTC", "PYPL", "UBER", "SNAP", "PLTR", "COIN", "SQ",
        "SHOP", "RBLX", "HOOD", "SOFI",
    ]

    results = []
    data = yf.download(tickers, period="2d", interval="1d", group_by="ticker", auto_adjust=True)

    for t in tickers:
        try:
            closes = data[t]["Close"].dropna().values
            if len(closes) >= 2:
                prev, curr = float(closes[-2]), float(closes[-1])
                change_pct = round((curr - prev) / prev * 100, 2)
                results.append({"ticker": t, "price": round(curr, 2), "change_pct": change_pct})
        except Exception:
            pass

    results.sort(key=lambda x: x["change_pct"], reverse=True)
    movers = {"gainers": results[:5], "losers": results[-5:][::-1]}

    await cache_set(cache_key, movers, ttl=900)
    return movers
