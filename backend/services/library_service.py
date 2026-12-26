"""Shared demo library limits and playlist cleanup."""

from datetime import datetime, timedelta

from sqlalchemy import or_
from sqlalchemy.orm import Session

from config import PUBLIC_DEMO_PLAYLIST_RETENTION_DAYS
from models import Note, Playlist, StudySession, Video, utc_now_naive


def delete_playlist_and_contents(db: Session, playlist: Playlist) -> None:
    video_ids = [
        row.id
        for row in db.query(Video.id).filter(Video.playlist_id == playlist.id).all()
    ]
    note_filter = (Note.target_type == "playlist", Note.target_id == playlist.id)
    db.query(Note).filter(*note_filter).delete(synchronize_session=False)
    if video_ids:
        db.query(Note).filter(
            Note.target_type == "playlist_video",
            Note.target_id.in_(video_ids),
        ).delete(synchronize_session=False)

    db.query(StudySession).filter(
        StudySession.playlist_id == playlist.id
    ).delete(synchronize_session=False)
    db.query(Video).filter(Video.playlist_id == playlist.id).delete(
        synchronize_session=False
    )
    db.delete(playlist)


def purge_inactive_playlists(
    db: Session,
    now: datetime | None = None,
) -> int:
    cutoff = (now or utc_now_naive()) - timedelta(
        days=PUBLIC_DEMO_PLAYLIST_RETENTION_DAYS
    )
    api_cutoff = (now or utc_now_naive()) - timedelta(days=30)
    expired = (
        db.query(Playlist)
        .filter(
            Playlist.user_id.is_(None),
            or_(
                Playlist.last_accessed_at.is_(None),
                Playlist.last_accessed_at <= cutoff,
                Playlist.api_data_fetched_at.is_(None),
                Playlist.api_data_fetched_at <= api_cutoff,
            ),
        )
        .all()
    )
    for playlist in expired:
        delete_playlist_and_contents(db, playlist)
    if expired:
        db.commit()
    return len(expired)
