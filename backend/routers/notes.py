"""Side notepad endpoints (scoped per user or guest)."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from auth import get_optional_user
from database import get_db
from models import Note, User, utc_now_naive
from schemas import NoteUpdateRequest

router = APIRouter(prefix="/notes", tags=["notes"])

ALLOWED_TARGET_TYPES = {"playlist_video", "one_shot", "playlist"}


def _validate_target(target_type: str) -> None:
    if target_type not in ALLOWED_TARGET_TYPES:
        raise HTTPException(status_code=400, detail=f"Invalid note target type: {target_type}")


@router.get("/{target_type}/{target_id}")
def get_note(
    target_type: str,
    target_id: int,
    db: Session = Depends(get_db),
    current_user: User | None = Depends(get_optional_user),
):
    _validate_target(target_type)
    uid = current_user.id if current_user else None
    owner_clause = Note.user_id == uid if uid is not None else Note.user_id.is_(None)
    note = (
        db.query(Note)
        .filter(owner_clause, Note.target_type == target_type, Note.target_id == target_id)
        .first()
    )
    if not note:
        return {"target_type": target_type, "target_id": target_id, "content": "", "updated_at": None}
    return {
        "target_type": target_type,
        "target_id": target_id,
        "content": note.content,
        "updated_at": note.updated_at.isoformat(),
    }


@router.put("/{target_type}/{target_id}")
def save_note(
    target_type: str,
    target_id: int,
    data: NoteUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User | None = Depends(get_optional_user),
):
    _validate_target(target_type)
    uid = current_user.id if current_user else None
    now = utc_now_naive()
    note = (
        db.query(Note)
        .filter(Note.target_type == target_type, Note.target_id == target_id)
        .first()
    )
    if note:
        note.content = data.content
        note.user_id = uid
        note.updated_at = now
    else:
        note = Note(
            user_id=uid,
            target_type=target_type,
            target_id=target_id,
            content=data.content,
            updated_at=now,
        )
        db.add(note)

    db.commit()
    db.refresh(note)
    return {
        "saved": True,
        "target_type": target_type,
        "target_id": target_id,
        "content": note.content,
        "updated_at": note.updated_at.isoformat(),
    }
