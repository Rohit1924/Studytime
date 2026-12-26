"""Educational discovery endpoints using a single reusable cached-search helper."""

from collections.abc import Callable

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from database import get_db
from services.analytics_service import log_search
from services.cache_service import (
    get_cached_search,
    purge_expired_cache,
    save_cached_search,
)
from services.youtube_service import (
    YouTubeAPIError,
    search_oneshot_videos,
    search_study_playlists,
)

router = APIRouter(tags=["discover"])


def _run_cached_discovery(
    db: Session,
    query: str,
    category: str,
    search_type: str,
    fetcher: Callable[..., list[dict]],
    result_key: str,
) -> dict:
    """Shared cache -> YouTube API -> log flow for both playlists and one-shots."""
    clean_q = query.strip()
    if not clean_q:
        return {"query": query, "category": category, "cached": False, "total": 0, result_key: []}

    purge_expired_cache(db)
    cached_results = get_cached_search(db, clean_q, category, search_type)
    if cached_results is not None:
        log_search(db, clean_q, category, search_type, cache_hit=True, result_count=len(cached_results))
        return {
            "query": clean_q,
            "category": category,
            "cached": True,
            "total": len(cached_results),
            result_key: cached_results,
        }

    try:
        items = fetcher(clean_q, category=category, max_results=12)
    except YouTubeAPIError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.message) from exc

    save_cached_search(db, clean_q, category, search_type, items)
    log_search(db, clean_q, category, search_type, cache_hit=False, result_count=len(items))
    return {
        "query": clean_q,
        "category": category,
        "cached": False,
        "total": len(items),
        result_key: items,
    }


@router.get("/discover-playlists")
def discover_playlists(
    q: str = Query(default=""),
    category: str = Query(default="All"),
    db: Session = Depends(get_db),
):
    return _run_cached_discovery(db, q, category, "playlist", search_study_playlists, "playlists")


@router.get("/discover-oneshots")
def discover_oneshots(
    q: str = Query(default=""),
    category: str = Query(default="All"),
    db: Session = Depends(get_db),
):
    return _run_cached_discovery(db, q, category, "one_shot", search_oneshot_videos, "videos")
