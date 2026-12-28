"""Playlist and video management endpoints (scoped per browser library)."""

import hashlib

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func
from sqlalchemy.orm import Session

from auth import get_browser_owner
from config import (
    PUBLIC_DEMO_LIMITS,
    PUBLIC_DEMO_MAX_PLAYLISTS,
    PUBLIC_DEMO_MAX_VIDEOS,
)
from database import get_db
from models import Playlist, User, Video, utc_now_naive
from schemas import AddPlaylistRequest
from services.library_service import (
    delete_playlist_and_contents,
    purge_inactive_playlists,
)
from services.youtube_helpers import extract_playlist_id
from services.youtube_service import YouTubeAPIError, get_playlist_videos

router = APIRouter(tags=["playlists"])


def _owner_filter(column, owner_key: str):
    return column == owner_key


def _serialize_video(video: Video) -> dict:
    return {
        "id": video.id,
        "playlist_id": video.playlist_id,
        "title": video.title,
        "video_id": video.video_id,
        "watched": int(video.watched or 0),
        "url": f"https://www.youtube.com/watch?v={video.video_id}",
    }


@router.post("/add-playlist")
def add_playlist(
    data: AddPlaylistRequest,
    db: Session = Depends(get_db),
    owner_key: str = Depends(get_browser_owner),
):
    yt_playlist_id = extract_playlist_id(data.url)
    if not yt_playlist_id:
        raise HTTPException(
            status_code=400,
            detail="Invalid YouTube playlist URL. Make sure it contains ?list=...",
        )

    existing_rows = (
        db.query(Playlist).filter(_owner_filter(Playlist.owner_key, owner_key)).all()
    )
    for existing in existing_rows:
        if extract_playlist_id(existing.url) == yt_playlist_id:
            if PUBLIC_DEMO_LIMITS:
                existing.last_accessed_at = utc_now_naive()
                db.commit()
            return {
                "message": "Playlist already exists in your library",
                "playlist_id": existing.id,
                "videos_added": 0,
                "already_exists": True,
            }

    remaining_videos = None

    try:
        yt_videos = get_playlist_videos(
            yt_playlist_id,
            max_results=remaining_videos + 1 if remaining_videos is not None else None,
        )
    except YouTubeAPIError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.message) from exc

    if remaining_videos is not None and len(yt_videos) > remaining_videos:
        raise HTTPException(
            status_code=409,
            detail=(
                f"This playlist exceeds the {remaining_videos} video slots left in the shared demo. "
                "Choose a smaller playlist or try again after an inactive playlist expires."
            ),
        )

    if not yt_videos:
        raise HTTPException(
            status_code=404,
            detail="No playable videos found in this playlist.",
        )

    # Keep legacy UNIQUE(url) constraint happy even if another user saved same playlist.
    canonical_url = f"https://www.youtube.com/playlist?list={yt_playlist_id}"
    if db.query(Playlist).filter(Playlist.url == canonical_url).first():
        owner_suffix = hashlib.sha256(owner_key.encode("utf-8")).hexdigest()[:24]
        canonical_url = f"{canonical_url}&owner={owner_suffix}"

    saved_at = utc_now_naive()
    playlist = Playlist(
        owner_key=owner_key,
        name=data.name.strip(),
        url=canonical_url,
        last_accessed_at=saved_at,
        api_data_fetched_at=saved_at,
    )
    db.add(playlist)
    db.flush()

    db.add_all(
        [
            Video(
                playlist_id=playlist.id,
                video_id=item["video_id"],
                title=item["title"],
                watched=0,
            )
            for item in yt_videos
        ]
    )
    db.commit()
    db.refresh(playlist)

    return {
        "message": "Playlist added successfully",
        "playlist_id": playlist.id,
        "videos_added": len(yt_videos),
        "already_exists": False,
    }


@router.get("/playlists")
def get_playlists(
    db: Session = Depends(get_db),
    owner_key: str = Depends(get_browser_owner),
):
    playlists = (
        db.query(Playlist)
        .filter(_owner_filter(Playlist.owner_key, owner_key))
        .order_by(Playlist.id.desc())
        .all()
    )
    if not playlists:
        return []

    pl_ids = [pl.id for pl in playlists]
    stats_rows = (
        db.query(
            Video.playlist_id,
            func.count(Video.id).label("total"),
            func.coalesce(func.sum(Video.watched), 0).label("watched"),
            func.min(Video.id).label("first_video_row_id"),
        )
        .filter(Video.playlist_id.in_(pl_ids))
        .group_by(Video.playlist_id)
        .all()
    )
    stats_map = {row.playlist_id: row for row in stats_rows}

    first_row_ids = [row.first_video_row_id for row in stats_rows if row.first_video_row_id]
    thumb_map: dict[int, str] = {}
    if first_row_ids:
        for vid_row in db.query(Video).filter(Video.id.in_(first_row_ids)).all():
            thumb_map[vid_row.playlist_id] = vid_row.video_id

    result = []
    for pl in playlists:
        row = stats_map.get(pl.id)
        total = int(row.total) if row else 0
        watched = int(row.watched) if row else 0
        progress = (watched / total) if total > 0 else 0.0
        result.append(
            {
                "id": pl.id,
                "name": pl.name,
                "url": pl.url,
                "video_count": total,
                "watched_count": watched,
                "progress": round(progress, 4),
                "thumbnail_video_id": thumb_map.get(pl.id),
            }
        )
    return result


@router.delete("/playlists/{playlist_id}")
def delete_playlist(
    playlist_id: int,
    db: Session = Depends(get_db),
    owner_key: str = Depends(get_browser_owner),
):
    playlist = (
        db.query(Playlist)
        .filter(Playlist.id == playlist_id, _owner_filter(Playlist.owner_key, owner_key))
        .first()
    )
    if not playlist:
        raise HTTPException(status_code=404, detail="Playlist not found")

    delete_playlist_and_contents(db, playlist)
    db.commit()
    return {"message": "Playlist deleted successfully", "playlist_id": playlist_id, "deleted": True}


@router.get("/playlists/{playlist_id}/videos")
def get_playlist_videos_from_db(
    playlist_id: int,
    db: Session = Depends(get_db),
    owner_key: str = Depends(get_browser_owner),
):
    playlist = (
        db.query(Playlist)
        .filter(Playlist.id == playlist_id, _owner_filter(Playlist.owner_key, owner_key))
        .first()
    )
    if not playlist:
        raise HTTPException(status_code=404, detail="Playlist not found")

    videos = (
        db.query(Video)
        .filter(Video.playlist_id == playlist_id)
        .order_by(Video.id.asc())
        .all()
    )
    serialized = [_serialize_video(v) for v in videos]
    return {
        "playlist_id": playlist_id,
        "name": playlist.name,
        "url": playlist.url,
        "total": len(serialized),
        "videos": serialized,
    }


@router.get("/playlists/{playlist_id}/progress")
def get_playlist_progress(
    playlist_id: int,
    db: Session = Depends(get_db),
    owner_key: str = Depends(get_browser_owner),
):
    playlist = (
        db.query(Playlist)
        .filter(Playlist.id == playlist_id, _owner_filter(Playlist.owner_key, owner_key))
        .first()
    )
    if not playlist:
        raise HTTPException(status_code=404, detail="Playlist not found")

    videos = (
        db.query(Video)
        .filter(Video.playlist_id == playlist_id)
        .order_by(Video.id.asc())
        .all()
    )
    total = len(videos)
    watched = sum(1 for v in videos if v.watched == 1)
    progress = (watched / total) if total > 0 else 0.0
    next_video = next((_serialize_video(v) for v in videos if v.watched == 0), None)
    return {
        "playlist_id": playlist_id,
        "total": total,
        "watched": watched,
        "progress": progress,
        "next_video": next_video,
    }


@router.put("/videos/{video_id}/watched")
def set_video_watched(
    video_id: int,
    watched: int = Query(default=1, ge=0, le=1),
    db: Session = Depends(get_db),
    owner_key: str = Depends(get_browser_owner),
):
    video = db.query(Video).filter(Video.id == video_id).first()
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")
    playlist = (
        db.query(Playlist)
        .filter(Playlist.id == video.playlist_id, _owner_filter(Playlist.owner_key, owner_key))
        .first()
    )
    if not playlist:
        raise HTTPException(status_code=403, detail="Not authorized to update this video")

    video.watched = watched
    db.commit()
    return {"message": "Video updated", "video_id": video_id, "watched": video.watched}


@router.get("/search")
def search_saved_videos(
    q: str = Query(default=""),
    playlist_id: int | None = None,
    db: Session = Depends(get_db),
    owner_key: str = Depends(get_browser_owner),
):
    query_text = q.strip()
    if not query_text:
        return {"query": q, "playlist_id": playlist_id, "total": 0, "videos": []}

    user_pl_ids = [
        r.id
        for r in db.query(Playlist.id).filter(_owner_filter(Playlist.owner_key, owner_key)).all()
    ]
    if not user_pl_ids:
        return {"query": query_text, "playlist_id": playlist_id, "total": 0, "videos": []}

    stmt = db.query(Video).filter(
        Video.playlist_id.in_(user_pl_ids),
        Video.title.ilike(f"%{query_text}%"),
    )
    if playlist_id is not None:
        stmt = stmt.filter(Video.playlist_id == playlist_id)

    videos = stmt.order_by(Video.id.asc()).limit(100).all()
    serialized = [_serialize_video(v) for v in videos]
    return {"query": query_text, "playlist_id": playlist_id, "total": len(serialized), "videos": serialized}
