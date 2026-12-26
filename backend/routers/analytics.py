"""Anonymous visitor tracking and project usage summary endpoints."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from schemas import VisitRequest
from services.analytics_service import get_analytics_summary, record_visit

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.post("/visit")
def track_visit(data: VisitRequest, db: Session = Depends(get_db)):
    return record_visit(db, data.visitor_id)


@router.get("/summary")
def analytics_summary(db: Session = Depends(get_db)):
    return get_analytics_summary(db)
