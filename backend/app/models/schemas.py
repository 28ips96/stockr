from pydantic import BaseModel
from typing import Optional, List


class Quote(BaseModel):
    ticker: str
    name: str
    price: float
    change: float
    change_pct: float
    volume: int
    market_cap: Optional[float] = None
    pe_ratio: Optional[float] = None
    week_52_high: Optional[float] = None
    week_52_low: Optional[float] = None


class OHLCVBar(BaseModel):
    timestamp: int  # unix ms
    open: float
    high: float
    low: float
    close: float
    volume: int


class TechnicalSignals(BaseModel):
    rsi: Optional[float] = None
    macd: Optional[float] = None
    macd_signal: Optional[float] = None
    sma_50: Optional[float] = None
    sma_200: Optional[float] = None
    bb_upper: Optional[float] = None
    bb_lower: Optional[float] = None
    trend: str = "neutral"  # bullish | bearish | neutral
    rsi_signal: str = "neutral"  # overbought | oversold | neutral


class Fundamentals(BaseModel):
    revenue: Optional[float] = None
    revenue_growth: Optional[float] = None
    eps: Optional[float] = None
    pe_ratio: Optional[float] = None
    pb_ratio: Optional[float] = None
    debt_to_equity: Optional[float] = None
    profit_margin: Optional[float] = None
    sector: Optional[str] = None
    industry: Optional[str] = None


class NewsItem(BaseModel):
    headline: str
    url: str
    source: str
    published_at: int  # unix timestamp
    sentiment: str = "neutral"  # positive | negative | neutral
    sentiment_score: float = 0.0


class AIAnalysis(BaseModel):
    ticker: str
    thesis: str
    bull_case: str
    bear_case: str
    risks: str
    sentiment: str  # Bullish | Bearish | Neutral
    generated_at: int


class ScreenerFilter(BaseModel):
    min_price: Optional[float] = None
    max_price: Optional[float] = None
    min_pe: Optional[float] = None
    max_pe: Optional[float] = None
    min_volume: Optional[int] = None
    rsi_oversold: bool = False   # RSI < 30
    rsi_overbought: bool = False  # RSI > 70
    sector: Optional[str] = None


class WatchlistItem(BaseModel):
    ticker: str
    notes: Optional[str] = None


class SearchResult(BaseModel):
    ticker: str
    name: str
    exchange: str
    type: str
