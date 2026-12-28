"""
Timezone-safe study session tracking and analytics.

Session states:
  0 = ended
  1 = running (time accumulates up to 120s grace window per heartbeat)
  2 = paused  (ZERO time accumulates while paused — fixes the old over-counting bug)
"""

from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from sqlalchemy.orm import Session

from config import APP_TIMEZONE
from models import StudySession, utc_now_naive

MAX_HEARTBEAT_GRACE_SECONDS = 120

STATUS_ENDED = 0
STATUS_RUNNING = 1
STATUS_PAUSED = 2


def get_app_tz():
    try:
        return ZoneInfo(APP_TIMEZONE)
    except ZoneInfoNotFoundError:
        return datetime.now().astimezone().tzinfo or timezone.utc


def utc_naive_to_local_date(dt: datetime) -> date:
    """Convert stored naive UTC timestamp to the configured local calendar date."""
    utc_dt = dt.replace(tzinfo=timezone.utc)
    return utc_dt.astimezone(get_app_tz()).date()


def local_today() -> date:
    return datetime.now(get_app_tz()).date()


def calculate_session_seconds(session: StudySession, now: datetime | None = None) -> int:
    total = float(session.seconds or 0.0)
    if session.active == STATUS_RUNNING:
        current = now or utc_now_naive()
        elapsed = (current - session.last_active_at).total_seconds()
        elapsed = max(0.0, min(elapsed, MAX_HEARTBEAT_GRACE_SECONDS))
        total += elapsed
    return int(total)


def _accrue_running_time(session: StudySession, now: datetime) -> None:
    if session.active == STATUS_RUNNING:
        elapsed = (now - session.last_active_at).total_seconds()
        elapsed = max(0.0, min(elapsed, MAX_HEARTBEAT_GRACE_SECONDS))
        session.seconds = float(session.seconds or 0.0) + elapsed
        session.last_active_at = now


def finalize_session(db: Session, session: StudySession) -> int:
    now = utc_now_naive()
    _accrue_running_time(session, now)
    session.active = STATUS_ENDED
    session.ended_at = now
    session.last_active_at = now
    db.commit()
    return int(session.seconds or 0)


def start_session(
    db: Session,
    owner_key: str | None = None,
    playlist_id: int | None = None,
    video_id: int | None = None,
    one_shot_id: int | None = None,
) -> StudySession:
    owner_clause = (
        StudySession.owner_key == owner_key
        if owner_key is not None
        else StudySession.owner_key.is_(None)
    )
    # End any previous running or paused session cleanly for this user.
    open_sessions = (
        db.query(StudySession)
        .filter(owner_clause, StudySession.active.in_([STATUS_RUNNING, STATUS_PAUSED]))
        .all()
    )
    for old_session in open_sessions:
        finalize_session(db, old_session)

    now = utc_now_naive()
    session = StudySession(
        owner_key=owner_key,
        playlist_id=playlist_id,
        video_id=video_id,
        one_shot_id=one_shot_id,
        started_at=now,
        last_active_at=now,
        ended_at=None,
        seconds=0.0,
        active=STATUS_RUNNING,
    )
    db.add(session)
    db.commit()
    db.refresh(session)
    return session


def heartbeat_session(db: Session, session: StudySession, playing: bool = True) -> dict:
    now = utc_now_naive()

    if session.active == STATUS_ENDED:
        return {
            "success": False,
            "message": "Study session already ended",
            "seconds": int(session.seconds or 0),
            "status": "ended",
            "active": False,
        }

    if playing:
        if session.active == STATUS_PAUSED:
            # Resume cleanly WITHOUT adding any paused duration.
            session.active = STATUS_RUNNING
            session.last_active_at = now
        else:
            _accrue_running_time(session, now)
    else:
        # Pause cleanly: save running time up to now, then freeze timer.
        if session.active == STATUS_RUNNING:
            _accrue_running_time(session, now)
        session.active = STATUS_PAUSED
        session.last_active_at = now

    db.commit()
    status_label = "running" if session.active == STATUS_RUNNING else "paused"
    return {
        "success": True,
        "session_id": session.id,
        "seconds": int(session.seconds or 0),
        "status": status_label,
        "active": session.active == STATUS_RUNNING,
    }


def pause_session(db: Session, session: StudySession) -> dict:
    return heartbeat_session(db, session, playing=False)


def resume_session(db: Session, session: StudySession) -> dict:
    return heartbeat_session(db, session, playing=True)


def compute_study_stats(db: Session, owner_key: str | None = None) -> dict:
    """
    Aggregate study time using local calendar dates (fixing the UTC/IST mismatch)
    and include live elapsed seconds from any currently active session.
    """
    owner_clause = (
        StudySession.owner_key == owner_key
        if owner_key is not None
        else StudySession.owner_key.is_(None)
    )
    today = local_today()
    yesterday = today - timedelta(days=1)
    week_start = today - timedelta(days=today.weekday())
    month_start = today.replace(day=1)
    daily_dates = [today - timedelta(days=offset) for offset in range(6, -1, -1)]
    daily_totals: dict[date, int] = {d: 0 for d in daily_dates}

    today_seconds = 0
    yesterday_seconds = 0
    week_seconds = 0
    month_seconds = 0
    active_session_seconds = 0

    now = utc_now_naive()
    # Fetch only sessions from the earliest needed date (with 1-day UTC buffer).
    earliest = min(month_start, daily_dates[0]) - timedelta(days=1)
    earliest_utc = datetime.combine(earliest, datetime.min.time())

    sessions = (
        db.query(StudySession)
        .filter(owner_clause, StudySession.started_at >= earliest_utc)
        .all()
    )

    for s in sessions:
        sec = calculate_session_seconds(s, now=now)
        if s.active == STATUS_RUNNING:
            active_session_seconds += sec

        s_date = utc_naive_to_local_date(s.started_at)
        if s_date == today:
            today_seconds += sec
        elif s_date == yesterday:
            yesterday_seconds += sec

        if week_start <= s_date <= today:
            week_seconds += sec
        if month_start <= s_date <= today:
            month_seconds += sec
        if s_date in daily_totals:
            daily_totals[s_date] += sec

    return {
        "timezone": APP_TIMEZONE,
        "today_seconds": today_seconds,
        "yesterday_seconds": yesterday_seconds,
        "week_seconds": week_seconds,
        "month_seconds": month_seconds,
        "active_session_seconds": active_session_seconds,
        "daily": [
            {
                "date": d.isoformat(),
                "day": d.strftime("%a"),
                "seconds": daily_totals[d],
            }
            for d in daily_dates
        ],
    }
