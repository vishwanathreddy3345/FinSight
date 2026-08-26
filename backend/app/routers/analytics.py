from typing import List, Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from backend.app.database import get_db
from backend.app.models.user import User
from backend.app.auth.dependencies import get_current_user
from backend.app.schemas.analytics import (
    DashboardOverview, CashFlowDataPoint, CategorySpendingPoint,
    MerchantSpendingPoint, AnalyticsFullResponse
)
from backend.app.services.analytics_service import AnalyticsService

router = APIRouter(prefix="/analytics", tags=["Analytics"])

@router.get("/overview", response_model=DashboardOverview)
def get_overview(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return AnalyticsService.get_kpi_overview(db, current_user.id)

@router.get("/cash-flow", response_model=List[CashFlowDataPoint])
def get_cash_flow(
    period: str = Query("6m", pattern="^(7d|30d|3m|6m|12m)$"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return AnalyticsService.get_cash_flow(db, current_user.id, period=period)

@router.get("/categories", response_model=List[CategorySpendingPoint])
def get_category_spending(
    period: str = Query("monthly", pattern="^(monthly|quarterly|yearly)$"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return AnalyticsService.get_category_spending(db, current_user.id, period=period)

@router.get("/merchants", response_model=List[MerchantSpendingPoint])
def get_merchants(
    limit: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return AnalyticsService.get_top_merchants(db, current_user.id, limit=limit)

@router.get("/full", response_model=AnalyticsFullResponse)
def get_full_analytics(
    period: str = Query("monthly", pattern="^(monthly|quarterly|yearly)$"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return AnalyticsService.get_full_analytics(db, current_user.id, period=period)
