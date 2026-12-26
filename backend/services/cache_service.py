"""
Server-side YouTube search cache only (single responsibility).

Follows YouTube API Services Developer Policy (Section III.E.4):
cached public metadata expires and is purged within <= 30 calendar days.
"""

import json
import re
from datetime import timedelta

from sqlalchemy.orm import Session

from config import MAX_SEARCH_CACHE_ENTRIES, SEARCH_CACHE_TTL_DAYS
from models import SearchCache, utc_now_naive

_WHITESPACE_RE = re.compile(r"\s+")
_SAFE_CHARS_RE = re.compile(r"[^\w\s+#.\-]")


def normalize_query(raw_query: str) -> str:
    """Normalize search text so equivalent queries share one cache entry."""
    cleaned = _SAFE_CHARS_RE.sub(" ", (raw_query or "").lower())
    return _WHITESPACE_RE.sub(" ", cleaned).strip()[:200]


def normalize_category(category: str) -> str:
    cleaned = _SAFE_CHARS_RE.sub(" ", (category or "All").strip())
    return _WHITESPACE_RE.sub(" ", cleaned).strip() or "All"


def build_cache_key(query: str, category: str, search_type: str) -> str:
    return (
        f"{(search_type or 'playlist').lower().strip()}|"
        f"{normalize_category(category).lower()}|"
        f"{normalize_query(query)}"
    )


def purge_expired_cache(db: Session) -> int:
    """Delete expired YouTube search cache entries."""
    now = utc_now_naive()
    deleted = (
        db.query(SearchCache)
        .filter(SearchCache.expires_at <= now)
        .delete(synchronize_session=False)
    )
    if deleted:
        db.commit()
    return deleted


def get_cached_search(
    db: Session,
    query: str,
    category: str,
    search_type: str,
) -> list[dict] | None:
    key = build_cache_key(query, category, search_type)
    entry = db.query(SearchCache).filter(SearchCache.cache_key == key).first()
    if not entry:
        return None
    if entry.expires_at <= utc_now_naive():
        db.delete(entry)
        db.commit()
        return None
    try:
        data = json.loads(entry.results_json)
        return data if isinstance(data, list) else None
    except json.JSONDecodeError:
        db.delete(entry)
        db.commit()
        return None


def save_cached_search(
    db: Session,
    query: str,
    category: str,
    search_type: str,
    results: list[dict],
) -> None:
    key = build_cache_key(query, category, search_type)
    now = utc_now_naive()
    ttl_days = max(1, min(SEARCH_CACHE_TTL_DAYS, 30))
    expires_at = now + timedelta(days=ttl_days)
    payload = json.dumps(results, ensure_ascii=False)

    entry = db.query(SearchCache).filter(SearchCache.cache_key == key).first()
    if entry:
        entry.results_json = payload
        entry.fetched_at = now
        entry.expires_at = expires_at
    else:
        excess = (
            db.query(SearchCache)
            .order_by(SearchCache.fetched_at.desc())
            .offset(MAX_SEARCH_CACHE_ENTRIES - 1)
            .all()
        )
        for stale_entry in excess:
            db.delete(stale_entry)
        db.add(
            SearchCache(
                cache_key=key,
                query_normalized=normalize_query(query),
                category=normalize_category(category),
                search_type=search_type,
                results_json=payload,
                fetched_at=now,
                expires_at=expires_at,
            )
        )
    db.commit()
