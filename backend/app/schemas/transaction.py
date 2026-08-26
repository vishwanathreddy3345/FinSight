from pydantic import BaseModel, Field, ConfigDict
from datetime import date, datetime
from typing import Optional, List

class TransactionBase(BaseModel):
    date: date
    description: str = Field(..., min_length=1, max_length=500)
    merchant: str = Field(..., min_length=1, max_length=255)
    amount: float = Field(..., gt=0)
    type: str = Field(..., pattern="^(INCOME|EXPENSE)$")
    category: str = Field(..., min_length=1, max_length=100)
    payment_method: str = Field(default="Credit Card", max_length=100)
    notes: Optional[str] = None

class TransactionCreate(TransactionBase):
    pass

class TransactionUpdate(BaseModel):
    date: Optional[date] = None
    description: Optional[str] = None
    merchant: Optional[str] = None
    amount: Optional[float] = Field(default=None, gt=0)
    type: Optional[str] = Field(default=None, pattern="^(INCOME|EXPENSE)$")
    category: Optional[str] = None
    payment_method: Optional[str] = None
    notes: Optional[str] = None

class TransactionOut(TransactionBase):
    id: int
    user_id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

class CategorySuggestionRequest(BaseModel):
    merchant: str
    description: Optional[str] = None

class CategorySuggestionResponse(BaseModel):
    category: str
    confidence: int
    rule_matched: Optional[str] = None
