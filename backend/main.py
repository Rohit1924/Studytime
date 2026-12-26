"""FastAPI entrypoint for StudyTube backend."""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config import CORS_ORIGINS, PUBLIC_DEMO_LIMITS, SEARCH_CACHE_TTL_DAYS
from database import SessionLocal, run_safe_migrations
from routers import analytics, discover, notes, oneshots, playlists, study
from services.analytics_service import purge_old_activity
from services.cache_service import purge_expired_cache
from services.library_service import purge_inactive_playlists


@asynccontextmanager
async def lifespan(_app: FastAPI):
    run_safe_migrations()
    db = SessionLocal()
    try:
        purge_expired_cache(db)
        purge_old_activity(db)
        if PUBLIC_DEMO_LIMITS:
            purge_inactive_playlists(db)
    finally:
        db.close()
    yield


app = FastAPI(
    title="StudyTube API",
    description="Distraction-free educational YouTube study tool API.",
    version="2.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

for router in (
    playlists.router,
    oneshots.router,
    discover.router,
    analytics.router,
    notes.router,
    study.router,
):
    app.include_router(router)


@app.get("/")
def home():
    return {
        "message": "StudyTube API v2.1",
        "cache_ttl_days": SEARCH_CACHE_TTL_DAYS,
    }


@app.get("/health")
def health():
    return {"status": "ok"}
