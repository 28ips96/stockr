from fastapi import APIRouter, HTTPException
from app.services.yfinance_service import get_quote, get_history
from app.services.analysis_service import get_full_analysis
from app.services.finnhub_service import get_news
from app.services.ai_service import get_ai_analysis

router = APIRouter(prefix="/stocks", tags=["stocks"])


@router.get("/{ticker}")
async def quote(ticker: str):
    data = await get_quote(ticker.upper())
    if not data:
        raise HTTPException(status_code=404, detail="Ticker not found")
    return data


@router.get("/{ticker}/history")
async def history(ticker: str, period: str = "6mo", interval: str = "1d"):
    bars = await get_history(ticker.upper(), period=period, interval=interval)
    return {"ticker": ticker.upper(), "bars": bars}


@router.get("/{ticker}/news")
async def news(ticker: str):
    items = await get_news(ticker.upper())
    return {"ticker": ticker.upper(), "news": items}


@router.get("/{ticker}/analysis")
async def analysis(ticker: str):
    return await get_full_analysis(ticker.upper())


@router.get("/{ticker}/ai")
async def ai_analysis(ticker: str):
    t = ticker.upper()
    quote = await get_quote(t)
    if not quote:
        raise HTTPException(status_code=404, detail="Ticker not found")
    full = await get_full_analysis(t)
    news_items = await get_news(t)
    return await get_ai_analysis(
        t,
        quote,
        full.get("technicals", {}),
        full.get("fundamentals", {}),
        news_items,
    )
