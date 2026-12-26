"""Saved One-Shot video library endpoints (scoped per user or guest)."""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from auth import get_optional_user
from database import get_db
from models import Note, OneShotVideo, StudySession, User, utc_now_naive
from schemas import SaveOneShotRequest

router = APIRouter(prefix="/oneshots", tags=["oneshots"])


def _owner_filter(user_id: int | None):
    return OneShotVideo.user_id == user_id if user_id is not None else OneShotVideo.user_id.is_(None)


def _serialize_oneshot(item: OneShotVideo) -> dict:
    return {
        "id": item.id,
        "video_id": item.video_id,
        "title": item.title,
        "channel_title": item.channel_title,
        "thumbnail": item.thumbnail or f"https://i.ytimg.com/vi/{item.video_id}/mqdefault.jpg",
        "description": item.description,
        "duration_seconds": item.duration_seconds,
        "duration_label": item.duration_label,
        "watched": int(item.watched or 0),
        "url": f"https://www.youtube.com/watch?v={item.video_id}",
    }


@router.get("")
def list_oneshots(
    db: Session = Depends(get_db),
    current_user: User | None = Depends(get_optional_user),
):
    uid = current_user.id if current_user else None
    items = (
        db.query(OneShotVideo)
        .filter(_owner_filter(uid))
        .order_by(OneShotVideo.id.desc())
        .all()
    )
    return [_serialize_oneshot(item) for item in items]


@router.post("")
def save_oneshot(
    data: SaveOneShotRequest,
    db: Session = Depends(get_db),
    current_user: User | None = Depends(get_optional_user),
):
    uid = current_user.id if current_user else None
    existing = (
        db.query(OneShotVideo)
        .filter(_owner_filter(uid), OneShotVideo.video_id == data.video_id.strip())
        .first()
    )
    if existing:
        return {
            "message": "One-shot video already saved",
            "already_exists": True,
            "oneshot": _serialize_oneshot(existing),
        }

    now = utc_now_naive()
    item = OneShotVideo(
        user_id=uid,
        video_id=data.video_id.strip(),
        title=data.title.strip(),
        channel_title=data.channel_title.strip(),
        thumbnail=data.thumbnail.strip(),
        description=data.description.strip(),
        duration_seconds=max(0, int(data.duration_seconds or 0)),
        duration_label=data.duration_label.strip(),
        watched=0,
        fetched_at=now,
        created_at=now,
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    return {
        "message": "One-shot video saved",
        "already_exists": False,
        "oneshot": _serialize_oneshot(item),
    }


@router.put("/{one_shot_id}/watched")
def set_oneshot_watched(
    one_shot_id: int,
    watched: int = Query(default=1, ge=0, le=1),
    db: Session = Depends(get_db),
    current_user: User | None = Depends(get_optional_user),
):
    uid = current_user.id if current_user else None
    item = (
        db.query(OneShotVideo)
        .filter(OneShotVideo.id == one_shot_id, _owner_filter(uid))
        .first()
    )
    if not item:
        raise HTTPException(status_code=404, detail="One-shot video not found")

    item.watched = watched
    db.commit()
    return {"message": "One-shot video updated", "one_shot_id": one_shot_id, "watched": item.watched}


@router.delete("/{one_shot_id}")
def delete_oneshot(
    one_shot_id: int,
    db: Session = Depends(get_db),
    current_user: User | None = Depends(get_optional_user),
):
    if current_user is None:
        raise HTTPException(status_code=401, detail="Sign in is required to delete a one-shot video.")

    uid = current_user.id
    item = (
        db.query(OneShotVideo)
        .filter(OneShotVideo.id == one_shot_id, _owner_filter(uid))
        .first()
    )
    if not item:
        raise HTTPException(status_code=404, detail="One-shot video not found")

    db.query(Note).filter(
        Note.target_type == "one_shot",
        Note.target_id == one_shot_id,
    ).delete(synchronize_session=False)
    db.query(StudySession).filter(StudySession.one_shot_id == one_shot_id).delete(
        synchronize_session=False
    )
    db.delete(item)
    db.commit()
    return {"message": "One-shot video removed", "deleted": True}
