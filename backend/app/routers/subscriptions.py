from typing import List, Optional
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session
from backend.app.database import get_db
from backend.app.models.user import User
from backend.app.auth.dependencies import get_current_user
from backend.app.schemas.subscription import (
    SubscriptionCreate, SubscriptionUpdate, SubscriptionOut, SubscriptionSummary
)
from backend.app.services.subscription_service import SubscriptionService

router = APIRouter(prefix="/subscriptions", tags=["Subscriptions"])

@router.get("", response_model=List[SubscriptionOut])
def list_subscriptions(
    status: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    subs = SubscriptionService.list_subscriptions(db, current_user.id, status=status)
    return [SubscriptionOut.model_validate(s) for s in subs]

@router.get("/summary", response_model=SubscriptionSummary)
def get_subscription_summary(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return SubscriptionService.get_subscription_summary(db, current_user.id)

@router.post("", response_model=SubscriptionOut, status_code=status.HTTP_201_CREATED)
def create_subscription(
    sub_in: SubscriptionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    sub = SubscriptionService.create_subscription(db, current_user.id, sub_in)
    return SubscriptionOut.model_validate(sub)

@router.get("/{id}", response_model=SubscriptionOut)
def get_subscription(
    id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    sub = SubscriptionService.get_subscription(db, current_user.id, id)
    return SubscriptionOut.model_validate(sub)

@router.patch("/{id}", response_model=SubscriptionOut)
def update_subscription(
    id: int,
    sub_in: SubscriptionUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    sub = SubscriptionService.update_subscription(db, current_user.id, id, sub_in)
    return SubscriptionOut.model_validate(sub)

@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_subscription(
    id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    SubscriptionService.delete_subscription(db, current_user.id, id)
    return None
