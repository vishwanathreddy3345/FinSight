from pydantic import BaseModel, Field, ConfigDict
from datetime import date, datetime
from typing import Optional

class GoalBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    target_amount: float = Field(..., gt=0)
    current_amount: float = Field(default=0.0, ge=0)
    target_date: date
    category: str = Field(default="Savings", max_length=100)

class GoalCreate(GoalBase):
    pass

class GoalUpdate(BaseModel):
    name: Optional[str] = None
    target_amount: Optional[float] = Field(default=None, gt=0)
    current_amount: Optional[float] = Field(default=None, ge=0)
    target_date: Optional[date] = None
    category: Optional[str] = None

class GoalOut(GoalBase):
    id: int
    user_id: int
    progress_percentage: float
    remaining_amount: float
    days_remaining: int
    required_monthly_contribution: float
    status: str  # "ON_TRACK", "BEHIND", "COMPLETED", "EXPIRED"
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
