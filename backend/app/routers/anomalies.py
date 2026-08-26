from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from backend.app.database import get_db
from backend.app.models.user import User
from backend.app.auth.dependencies import get_current_user
from backend.app.schemas.anomaly import AnomalySummary
from backend.app.services.anomaly_service import AnomalyService

router = APIRouter(prefix="/anomalies", tags=["Anomaly Detection"])

@router.get("", response_model=AnomalySummary)
def get_anomalies(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return AnomalyService.get_anomaly_summary(db, current_user.id)
