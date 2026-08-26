from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from backend.app.database import get_db
from backend.app.models.user import User
from backend.app.auth.dependencies import get_current_user
from backend.app.schemas.investment import (
    InvestmentCreate, InvestmentUpdate, InvestmentOut, PortfolioSummary
)
from backend.app.services.investment_service import InvestmentService

router = APIRouter(prefix="/investments", tags=["Investments"])

@router.get("", response_model=PortfolioSummary)
def get_portfolio(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return InvestmentService.get_portfolio_summary(db, current_user.id)

@router.post("", response_model=InvestmentOut, status_code=status.HTTP_201_CREATED)
def create_investment(
    inv_in: InvestmentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return InvestmentService.create_investment(db, current_user.id, inv_in)

@router.patch("/{id}", response_model=InvestmentOut)
def update_investment(
    id: int,
    inv_in: InvestmentUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return InvestmentService.update_investment(db, current_user.id, id, inv_in)

@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_investment(
    id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    InvestmentService.delete_investment(db, current_user.id, id)
    return None
