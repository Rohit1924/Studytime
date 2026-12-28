"""Study timer and statistics endpoints (scoped per user or guest)."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from auth import get_browser_owner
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


def _get_session_or_404(db: Session, session_id: int, owner_key: str) -> StudySession:
    session = db.query(StudySession).filter(StudySession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Study session not found")
    owner_matches = session.owner_key == owner_key
    if not owner_matches:
        raise HTTPException(status_code=403, detail="Not authorized to control this study session")
    return session


@router.post("/start")
def start_study_session(
    data: StudyStartRequest,
    db: Session = Depends(get_db),
    owner_key: str = Depends(get_browser_owner),
):
    purge_old_activity(db)
    session = start_session(
        db,
        owner_key=owner_key,
        playlist_id=data.playlist_id,
        video_id=data.video_id,
        one_shot_id=data.one_shot_id,
    )
    return {"success": True, "session_id": session.id, "seconds": 0, "status": "running"}


@router.post("/heartbeat")
def study_heartbeat(
    data: StudyHeartbeatRequest,
    db: Session = Depends(get_db),
    owner_key: str = Depends(get_browser_owner),
):
    session = _get_session_or_404(db, data.session_id, owner_key)
    return heartbeat_session(db, session, playing=data.playing)


@router.post("/pause")
def study_pause(
    data: StudySessionIdRequest,
    db: Session = Depends(get_db),
    owner_key: str = Depends(get_browser_owner),
):
    session = _get_session_or_404(db, data.session_id, owner_key)
    return pause_session(db, session)


@router.post("/resume")
def study_resume(
    data: StudySessionIdRequest,
    db: Session = Depends(get_db),
    owner_key: str = Depends(get_browser_owner),
):
    session = _get_session_or_404(db, data.session_id, owner_key)
    return resume_session(db, session)


@router.post("/stop")
def stop_study_session(
    data: StudySessionIdRequest,
    db: Session = Depends(get_db),
    owner_key: str = Depends(get_browser_owner),
):
    session = _get_session_or_404(db, data.session_id, owner_key)
    total = finalize_session(db, session) if session.active != STATUS_ENDED else int(session.seconds or 0)
    return {"success": True, "session_id": session.id, "seconds": total, "status": "ended"}


@router.get("/stats")
def study_stats(
    db: Session = Depends(get_db),
    owner_key: str = Depends(get_browser_owner),
):
    return compute_study_stats(db, owner_key=owner_key)
