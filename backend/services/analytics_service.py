"""Anonymous visitor, search logging, and API quota savings analytics."""

from datetime import timedelta

from sqlalchemy import func
from sqlalchemy.orm import Session

from config import (
    PUBLIC_DEMO_ACTIVITY_RETENTION_DAYS,
    PUBLIC_DEMO_LIMITS,
    SEARCH_CACHE_TTL_DAYS,
)
from models import SearchCache, SearchLog, StudySession, VisitLog, utc_now_naive
from services.cache_service import normalize_category, normalize_query
from services.study_service import local_today


def purge_old_activity(db: Session) -> int:
    """Keep anonymous analytics and study history bounded for the public demo."""
    if not PUBLIC_DEMO_LIMITS:
        return 0

    cutoff = utc_now_naive() - timedelta(days=PUBLIC_DEMO_ACTIVITY_RETENTION_DAYS)
    deleted = 0
    for model, column, threshold in (
        (SearchLog, SearchLog.created_at, cutoff),
        (VisitLog, VisitLog.visit_date, cutoff.date()),
        (StudySession, StudySession.started_at, cutoff),
    ):
        deleted += (
            db.query(model)
            .filter(column < threshold)
            .delete(synchronize_session=False)
        )
    if deleted:
        db.commit()
    return deleted


def log_search(
    db: Session,
    query: str,
    category: str,
    search_type: str,
    cache_hit: bool,
    result_count: int,
) -> None:
    purge_old_activity(db)
    db.add(
        SearchLog(
            query_normalized=normalize_query(query) or "empty",
            category=normalize_category(category),
            search_type=search_type,
            cache_hit=bool(cache_hit),
            result_count=int(result_count),
            created_at=utc_now_naive(),
        )
    )
    db.commit()


def record_visit(db: Session, visitor_id: str) -> dict:
    """Record one anonymous visit per visitor per local calendar day."""
    purge_old_activity(db)
    today = local_today()
    clean_id = (visitor_id or "").strip()[:100]
    existing = (
        db.query(VisitLog)
        .filter(VisitLog.visitor_id == clean_id, VisitLog.visit_date == today)
        .first()
    )
    if not existing:
        db.add(
            VisitLog(
                visitor_id=clean_id,
                visit_date=today,
                created_at=utc_now_naive(),
            )
        )
        db.commit()
    return {"recorded": True, "date": today.isoformat()}


def get_analytics_summary(db: Session) -> dict:
    """Aggregate anonymous visitor counts, searches, and cache savings."""
    purge_old_activity(db)
    today = local_today()
    month_start = today.replace(day=1)
    activity_cutoff_date = today - timedelta(
        days=PUBLIC_DEMO_ACTIVITY_RETENTION_DAYS
    )
    activity_cutoff_time = utc_now_naive() - timedelta(
        days=PUBLIC_DEMO_ACTIVITY_RETENTION_DAYS
    )

    today_visitors = (
        db.query(func.count(func.distinct(VisitLog.visitor_id)))
        .filter(VisitLog.visit_date == today)
        .scalar()
        or 0
    )
    monthly_visitors = (
        db.query(func.count(func.distinct(VisitLog.visitor_id)))
        .filter(VisitLog.visit_date >= month_start, VisitLog.visit_date <= today)
        .scalar()
        or 0
    )
    total_visitors = (
        db.query(func.count(func.distinct(VisitLog.visitor_id)))
        .filter(VisitLog.visit_date >= activity_cutoff_date)
        .scalar()
        or 0
    )
    total_searches = (
        db.query(func.count(SearchLog.id))
        .filter(SearchLog.created_at >= activity_cutoff_time)
        .scalar()
        or 0
    )
    cache_hits = (
        db.query(func.count(SearchLog.id))
        .filter(
            SearchLog.cache_hit.is_(True),
            SearchLog.created_at >= activity_cutoff_time,
        )
        .scalar()
        or 0
    )
    active_cache_entries = (
        db.query(func.count(SearchCache.id))
        .filter(SearchCache.expires_at > utc_now_naive())
        .scalar()
        or 0
    )
    top_rows = (
        db.query(SearchLog.query_normalized, func.count(SearchLog.id).label("cnt"))
        .filter(SearchLog.created_at >= activity_cutoff_time)
        .group_by(SearchLog.query_normalized)
        .order_by(func.count(SearchLog.id).desc())
        .limit(6)
        .all()
    )
    cache_hit_rate = (
        round((cache_hits / total_searches) * 100, 1) if total_searches > 0 else 0.0
    )

    return {
        "today_visitors": int(today_visitors),
        "monthly_visitors": int(monthly_visitors),
        "total_visitors": int(total_visitors),
        "total_searches": int(total_searches),
        "cache_hits": int(cache_hits),
        "api_calls_saved": int(cache_hits),
        "cache_hit_rate": cache_hit_rate,
        "cached_queries": int(active_cache_entries),
        "cache_ttl_days": SEARCH_CACHE_TTL_DAYS,
        "top_queries": [{"query": q, "count": int(c)} for q, c in top_rows],
    }
