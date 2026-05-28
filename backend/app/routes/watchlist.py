from fastapi import APIRouter, HTTPException
from app.models.schemas import WatchlistItem

router = APIRouter(prefix="/watchlist", tags=["watchlist"])

# In-memory store for Phase 1 (replace with Supabase in Phase 5)
_watchlist: list[dict] = []


@router.get("/")
async def get_watchlist():
    return _watchlist


@router.post("/")
async def add_to_watchlist(item: WatchlistItem):
    if any(w["ticker"] == item.ticker.upper() for w in _watchlist):
        raise HTTPException(status_code=400, detail="Already in watchlist")
    entry = {"ticker": item.ticker.upper(), "notes": item.notes}
    _watchlist.append(entry)
    return entry


@router.delete("/{ticker}")
async def remove_from_watchlist(ticker: str):
    global _watchlist
    before = len(_watchlist)
    _watchlist = [w for w in _watchlist if w["ticker"] != ticker.upper()]
    if len(_watchlist) == before:
        raise HTTPException(status_code=404, detail="Not in watchlist")
    return {"removed": ticker.upper()}
