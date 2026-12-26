"""Study timer and statistics endpoints (scoped per user or guest)."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from auth import get_optional_user
from config import PUBLIC_DEMO_LIMITS
from database import get_db
from models import Playlist, StudySession, User, utc_now_naive
from schemas import (
    StudyHeartbeatRequest,
    StudySessionIdRequest,
    StudyStartRequest,
)
from services.analytics_service import purge_old_activity
from services.study_service import (
    STATUS_ENDED,
    compute_study_stats,
    finalize_session,
    heartbeat_session,
    pause_session,
    resume_session,
    start_session,
)

router = APIRouter(prefix="/study", tags=["study"])


def _get_session_or_404(db: Session, session_id: int) -> StudySession:
    session = db.query(StudySession).filter(StudySession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Study session not found")
    return session


@router.post("/start")
def start_study_session(
    data: StudyStartRequest,
    db: Session = Depends(get_db),
    current_user: User | None = Depends(get_optional_user),
):
    purge_old_activity(db)
    uid = current_user.id if current_user else None
    session = start_session(
        db,
        user_id=uid,
        playlist_id=data.playlist_id,
        video_id=data.video_id,
        one_shot_id=data.one_shot_id,
    )
    if PUBLIC_DEMO_LIMITS and uid is None and data.playlist_id is not None:
        db.query(Playlist).filter(
            Playlist.id == data.playlist_id,
            Playlist.user_id.is_(None),
        ).update(
            {Playlist.last_accessed_at: utc_now_naive()},
            synchronize_session=False,
        )
        db.commit()
    return {"success": True, "session_id": session.id, "seconds": 0, "status": "running"}


@router.post("/heartbeat")
def study_heartbeat(data: StudyHeartbeatRequest, db: Session = Depends(get_db)):
    session = _get_session_or_404(db, data.session_id)
    if PUBLIC_DEMO_LIMITS and session.user_id is None and session.playlist_id is not None:
        db.query(Playlist).filter(
            Playlist.id == session.playlist_id,
            Playlist.user_id.is_(None),
        ).update(
            {Playlist.last_accessed_at: utc_now_naive()},
            synchronize_session=False,
        )
    return heartbeat_session(db, session, playing=data.playing)


@router.post("/pause")
def study_pause(data: StudySessionIdRequest, db: Session = Depends(get_db)):
    session = _get_session_or_404(db, data.session_id)
    return pause_session(db, session)


@router.post("/resume")
def study_resume(data: StudySessionIdRequest, db: Session = Depends(get_db)):
    session = _get_session_or_404(db, data.session_id)
    return resume_session(db, session)


@router.post("/stop")
def stop_study_session(data: StudySessionIdRequest, db: Session = Depends(get_db)):
    session = _get_session_or_404(db, data.session_id)
    total = finalize_session(db, session) if session.active != STATUS_ENDED else int(session.seconds or 0)
    return {"success": True, "session_id": session.id, "seconds": total, "status": "ended"}


@router.get("/stats")
def study_stats(
    db: Session = Depends(get_db),
    current_user: User | None = Depends(get_optional_user),
):
    uid = current_user.id if current_user else None
    return compute_study_stats(db, user_id=uid)
