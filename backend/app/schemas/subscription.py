from pydantic import BaseModel, Field, ConfigDict
from datetime import date, datetime
from typing import Optional, List

class SubscriptionBase(BaseModel):
    merchant: str = Field(..., min_length=1, max_length=255)
    amount: float = Field(..., gt=0)
    billing_cycle: str = Field(..., pattern="^(MONTHLY|YEARLY|WEEKLY)$")
    next_billing_date: date
    category: str = Field(default="Entertainment", max_length=100)
    status: str = Field(default="ACTIVE", pattern="^(ACTIVE|PAUSED|CANCELLED)$")

class SubscriptionCreate(SubscriptionBase):
    pass

class SubscriptionUpdate(BaseModel):
    merchant: Optional[str] = None
    amount: Optional[float] = Field(default=None, gt=0)
    billing_cycle: Optional[str] = Field(default=None, pattern="^(MONTHLY|YEARLY|WEEKLY)$")
    next_billing_date: Optional[date] = None
    category: Optional[str] = None
    status: Optional[str] = Field(default=None, pattern="^(ACTIVE|PAUSED|CANCELLED)$")

class SubscriptionOut(SubscriptionBase):
    id: int
    user_id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

class DuplicateAlert(BaseModel):
    merchant: str
    subscription_ids: List[int]
    amounts: List[float]
    message: str

class SubscriptionSummary(BaseModel):
    total_monthly_cost: float
    total_yearly_cost: float
    active_count: int
    paused_count: int
    upcoming_payments: List[SubscriptionOut]
    potential_duplicates: List[DuplicateAlert]
