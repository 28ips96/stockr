# Stockr 📈

AI-powered stock discovery, analysis & recommendation app. Built entirely free.

## Stack
- **Frontend**: Next.js 14 + Tailwind CSS + TradingView Lightweight Charts
- **Backend**: Python FastAPI
- **Data**: yfinance (free) + Finnhub API (free tier)
- **Cache**: Upstash Redis (free tier)
- **Database**: Supabase (free tier)
- **AI**: Claude Haiku via Anthropic API

## Features
- Stock discovery (trending, movers, screener)
- Interactive price charts
- Technical analysis (RSI, MACD, Bollinger Bands, SMAs)
- Fundamental data (P/E, EPS, revenue growth)
- AI-generated buy/sell thesis via Claude
- News + sentiment analysis
- Watchlist

## Getting Started

### Backend
```bash
cd backend
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env  # fill in your API keys
uvicorn app.main:app --reload
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

## API Keys (all free)
- [Finnhub](https://finnhub.io) — free 60 req/min
- [Anthropic](https://console.anthropic.com) — $5 free credits
- [Supabase](https://supabase.com) — free 500MB
- [Upstash](https://upstash.com) — free Redis

## API Endpoints
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /stocks/:ticker | Quote + basic info |
| GET | /stocks/:ticker/history | OHLCV bars |
| GET | /stocks/:ticker/news | News + sentiment |
| GET | /stocks/:ticker/analysis | Technicals + fundamentals |
| GET | /stocks/:ticker/ai | Claude AI thesis |
| GET | /screener/movers | Top gainers/losers |
| GET | /screener/trending | Trending stocks |
| POST | /screener/filter | Custom screener |
| GET | /search?q= | Symbol search |
| GET | /watchlist | Get watchlist |
| POST | /watchlist | Add to watchlist |
| DELETE | /watchlist/:ticker | Remove from watchlist |
