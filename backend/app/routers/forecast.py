from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from backend.app.database import get_db
from backend.app.models.user import User
from backend.app.auth.dependencies import get_current_user
from backend.app.schemas.forecast import ForecastResponse
from backend.app.services.forecast_service import ForecastService

router = APIRouter(prefix="/forecast", tags=["Forecasting"])

@router.get("", response_model=ForecastResponse)
def get_forecast(
    horizon: int = Query(3, ge=1, le=6),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return ForecastService.generate_forecast(db, current_user.id, horizon_months=horizon)
