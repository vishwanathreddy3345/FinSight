from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from backend.app.database import get_db
from backend.app.models.user import User
from backend.app.auth.dependencies import get_current_user
from backend.app.schemas.insight import InsightSummary, InsightOut
from backend.app.services.insights_service import InsightsService

router = APIRouter(prefix="/insights", tags=["Financial Insights"])

@router.get("", response_model=InsightSummary)
def get_insights(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return InsightsService.get_insights_summary(db, current_user.id)

@router.patch("/{id}/read", response_model=InsightOut)
def mark_read(
    id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return InsightsService.mark_as_read(db, current_user.id, id)
