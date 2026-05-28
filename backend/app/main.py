from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.routes import stocks, screener, search, watchlist

app = FastAPI(title="Stockr API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins.split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(stocks.router)
app.include_router(screener.router)
app.include_router(search.router)
app.include_router(watchlist.router)


@app.get("/health")
async def health():
    return {"status": "ok", "app": "stockr"}
