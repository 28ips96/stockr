from fastapi import APIRouter
from app.services.yfinance_service import get_movers
from app.services.screener_service import get_trending, run_screener
from app.models.schemas import ScreenerFilter

router = APIRouter(prefix="/screener", tags=["screener"])


@router.get("/movers")
async def movers():
    return await get_movers()


@router.get("/trending")
async def trending():
    return await get_trending()


@router.post("/filter")
async def screener(filters: ScreenerFilter):
    return await run_screener(filters.model_dump(exclude_none=True))
