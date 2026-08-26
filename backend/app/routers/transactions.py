from datetime import date
from typing import Optional
import math
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session
from backend.app.database import get_db
from backend.app.models.user import User
from backend.app.auth.dependencies import get_current_user
from backend.app.schemas.transaction import (
    TransactionCreate, TransactionUpdate, TransactionOut,
    CategorySuggestionRequest, CategorySuggestionResponse
)
from backend.app.schemas.common import PaginatedResponse
from backend.app.services.transaction_service import TransactionService

router = APIRouter(prefix="/transactions", tags=["Transactions"])

@router.post("/suggest-category", response_model=CategorySuggestionResponse)
def suggest_category(
    req: CategorySuggestionRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return TransactionService.suggest_category(db, req.merchant, req.description)

@router.get("", response_model=PaginatedResponse[TransactionOut])
def list_transactions(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    search: Optional[str] = None,
    category: Optional[str] = None,
    type: Optional[str] = None,
    payment_method: Optional[str] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    min_amount: Optional[float] = None,
    max_amount: Optional[float] = None,
    sort_by: str = Query("date", pattern="^(date|amount|category|merchant|type)$"),
    sort_order: str = Query("desc", pattern="^(asc|desc)$"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    items, total = TransactionService.list_transactions(
        db=db,
        user_id=current_user.id,
        page=page,
        page_size=page_size,
        search=search,
        category=category,
        type=type,
        payment_method=payment_method,
        start_date=start_date,
        end_date=end_date,
        min_amount=min_amount,
        max_amount=max_amount,
        sort_by=sort_by,
        sort_order=sort_order
    )
    total_pages = max(1, math.ceil(total / page_size))
    return PaginatedResponse[TransactionOut](
        items=[TransactionOut.model_validate(i) for i in items],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages
    )

@router.post("", response_model=TransactionOut, status_code=status.HTTP_201_CREATED)
def create_transaction(
    txn_in: TransactionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    txn = TransactionService.create_transaction(db, current_user.id, txn_in)
    return TransactionOut.model_validate(txn)

@router.get("/{id}", response_model=TransactionOut)
def get_transaction(
    id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    txn = TransactionService.get_transaction(db, current_user.id, id)
    return TransactionOut.model_validate(txn)

@router.patch("/{id}", response_model=TransactionOut)
def update_transaction(
    id: int,
    txn_in: TransactionUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    txn = TransactionService.update_transaction(db, current_user.id, id, txn_in)
    return TransactionOut.model_validate(txn)

@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_transaction(
    id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    TransactionService.delete_transaction(db, current_user.id, id)
    return None
