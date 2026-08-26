from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from backend.app.database import get_db
from backend.app.models.user import User
from backend.app.auth.dependencies import get_current_user
from backend.app.schemas.health_score import HealthScoreOut
from backend.app.services.health_score_service import HealthScoreService

router = APIRouter(prefix="/health-score", tags=["Financial Health Score"])

@router.get("", response_model=HealthScoreOut)
def get_health_score(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return HealthScoreService.calculate_health_score(db, current_user.id)
