from fastapi import APIRouter
from app.services.finnhub_service import search_symbols

router = APIRouter(prefix="/search", tags=["search"])


@router.get("/")
async def search(q: str):
    if len(q) < 1:
        return []
    return await search_symbols(q)
