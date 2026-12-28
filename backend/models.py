"""SQLAlchemy ORM models for StudyTube."""

from datetime import datetime, timezone

from sqlalchemy import (
    Boolean,
    Column,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
)

from database import Base


def utc_now_naive() -> datetime:
    """Return naive UTC datetime matching the existing database schema."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


class User(Base):
    """Lightweight student account for saving personal data across visits."""

    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(60), unique=True, index=True, nullable=False)
    display_name = Column(String(100), nullable=False)
    password_hash = Column(String(255), nullable=False)
    created_at = Column(DateTime, default=utc_now_naive, nullable=False)


class Playlist(Base):
    __tablename__ = "playlists"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, index=True, nullable=True)
    owner_key = Column(String(128), index=True, nullable=True)
    name = Column(String, nullable=False)
    url = Column(String, unique=True, nullable=False)
    last_accessed_at = Column(DateTime, nullable=True)
    api_data_fetched_at = Column(DateTime, nullable=True)


class Video(Base):
    __tablename__ = "videos"

    id = Column(Integer, primary_key=True, index=True)
    playlist_id = Column(Integer, ForeignKey("playlists.id"), index=True, nullable=False)
    video_id = Column(String, index=True, nullable=False)
    title = Column(String, nullable=False)
    watched = Column(Integer, default=0, nullable=False)


class OneShotVideo(Base):
    """Saved single educational one-shot video (long-form focused learning)."""

    __tablename__ = "one_shot_videos"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, index=True, nullable=True)
    owner_key = Column(String(128), index=True, nullable=True)
    video_id = Column(String, index=True, nullable=False)
    title = Column(String, nullable=False)
    channel_title = Column(String, default="", nullable=False)
    thumbnail = Column(String, default="", nullable=False)
    description = Column(Text, default="", nullable=False)
    duration_seconds = Column(Integer, default=0, nullable=False)
    duration_label = Column(String, default="", nullable=False)
    watched = Column(Integer, default=0, nullable=False)
    fetched_at = Column(DateTime, default=utc_now_naive, nullable=False)
    created_at = Column(DateTime, default=utc_now_naive, nullable=False)


class StudySession(Base):
    """
    Study timer sessions.
    active: 0 = ended, 1 = running, 2 = paused (zero time counted while paused).
    """

    __tablename__ = "study_sessions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, index=True, nullable=True)
    owner_key = Column(String(128), index=True, nullable=True)
    playlist_id = Column(Integer, ForeignKey("playlists.id"), nullable=True)
    video_id = Column(Integer, ForeignKey("videos.id"), nullable=True)
    one_shot_id = Column(Integer, nullable=True)
    started_at = Column(DateTime, nullable=False)
    last_active_at = Column(DateTime, nullable=False)
    ended_at = Column(DateTime, nullable=True)
    seconds = Column(Float, default=0.0, nullable=False)
    active = Column(Integer, default=1, nullable=False)


class Note(Base):
    """Side notepad entries linked to a playlist video or one-shot video."""

    __tablename__ = "notes"
    __table_args__ = (
        UniqueConstraint("owner_key", "target_type", "target_id", name="uq_note_owner_target"),
    )

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, index=True, nullable=True)
    owner_key = Column(String(128), index=True, nullable=True)
    target_type = Column(String(32), nullable=False, index=True)
    target_id = Column(Integer, nullable=False, index=True)
    content = Column(Text, default="", nullable=False)
    updated_at = Column(DateTime, default=utc_now_naive, nullable=False)


class SearchCache(Base):
    """
    Shared server-side cache for YouTube search results to save API quota.
    Strictly expires within <= 30 days per YouTube API policy Section III.E.4.
    """

    __tablename__ = "search_cache"

    id = Column(Integer, primary_key=True, index=True)
    cache_key = Column(String(255), unique=True, index=True, nullable=False)
    query_normalized = Column(String(255), nullable=False)
    category = Column(String(100), default="All", nullable=False)
    search_type = Column(String(32), nullable=False)
    results_json = Column(Text, nullable=False)
    fetched_at = Column(DateTime, default=utc_now_naive, nullable=False)
    expires_at = Column(DateTime, nullable=False, index=True)


class SearchLog(Base):
    """Lightweight anonymous analytics for search volume and API quota savings."""

    __tablename__ = "search_logs"

    id = Column(Integer, primary_key=True, index=True)
    query_normalized = Column(String(255), nullable=False, index=True)
    category = Column(String(100), default="All", nullable=False)
    search_type = Column(String(32), nullable=False)
    cache_hit = Column(Boolean, default=False, nullable=False)
    result_count = Column(Integer, default=0, nullable=False)
    created_at = Column(DateTime, default=utc_now_naive, nullable=False, index=True)


class VisitLog(Base):
    """Anonymous unique daily visit counter (no personal data stored)."""

    __tablename__ = "visit_logs"
    __table_args__ = (
        UniqueConstraint("visitor_id", "visit_date", name="uq_visitor_day"),
    )

    id = Column(Integer, primary_key=True, index=True)
    visitor_id = Column(String(100), nullable=False, index=True)
    visit_date = Column(Date, nullable=False, index=True)
    created_at = Column(DateTime, default=utc_now_naive, nullable=False)
