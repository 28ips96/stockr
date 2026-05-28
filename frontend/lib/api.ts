const BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

async function req<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${path}`, options);
  if (!res.ok) throw new Error(`API error ${res.status}`);
  return res.json();
}

export const api = {
  quote: (ticker: string) => req<Quote>(`/stocks/${ticker}`),
  history: (ticker: string, period = "6mo") =>
    req<{ ticker: string; bars: Bar[] }>(`/stocks/${ticker}/history?period=${period}`),
  news: (ticker: string) =>
    req<{ ticker: string; news: NewsItem[] }>(`/stocks/${ticker}/news`),
  analysis: (ticker: string) => req<Analysis>(`/stocks/${ticker}/analysis`),
  aiAnalysis: (ticker: string) => req<AIAnalysis>(`/stocks/${ticker}/ai`),
  movers: () => req<Movers>(`/screener/movers`),
  trending: () => req<TrendingItem[]>(`/screener/trending`),
  screener: (filters: object) =>
    req<ScreenerResult[]>(`/screener/filter`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(filters),
    }),
  search: (q: string) => req<SearchResult[]>(`/search?q=${encodeURIComponent(q)}`),
  getWatchlist: () => req<WatchlistItem[]>(`/watchlist`),
  addToWatchlist: (ticker: string, notes?: string) =>
    req(`/watchlist`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ ticker, notes }),
    }),
  removeFromWatchlist: (ticker: string) =>
    req(`/watchlist/${ticker}`, { method: "DELETE" }),
};

export interface Quote {
  ticker: string; name: string; price: number; change: number;
  change_pct: number; volume: number; market_cap: number | null;
  pe_ratio: number | null; week_52_high: number | null; week_52_low: number | null;
}
export interface Bar { timestamp: number; open: number; high: number; low: number; close: number; volume: number; }
export interface NewsItem { headline: string; url: string; source: string; published_at: number; sentiment: string; sentiment_score: number; }
export interface Analysis { ticker: string; technicals: Technicals; fundamentals: Fundamentals; }
export interface Technicals { rsi: number; macd: number; macd_signal: number; sma_50: number; sma_200: number; bb_upper: number; bb_lower: number; trend: string; rsi_signal: string; }
export interface Fundamentals { revenue: number | null; revenue_growth: number | null; eps: number | null; pe_ratio: number | null; pb_ratio: number | null; debt_to_equity: number | null; profit_margin: number | null; sector: string | null; industry: string | null; }
export interface AIAnalysis { ticker: string; thesis: string; bull_case: string; bear_case: string; risks: string; sentiment: string; generated_at: number; }
export interface Movers { gainers: TrendingItem[]; losers: TrendingItem[]; }
export interface TrendingItem { ticker: string; price: number; change_pct: number; volume?: number; }
export interface ScreenerResult { ticker: string; name: string; price: number; pe_ratio: number | null; sector: string | null; volume: number; }
export interface SearchResult { ticker: string; name: string; exchange: string; type: string; }
export interface WatchlistItem { ticker: string; notes: string | null; }
