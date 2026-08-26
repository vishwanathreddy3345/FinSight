from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import List

class InsightOut(BaseModel):
    id: int
    user_id: int
    type: str
    title: str
    description: str
    severity: str  # INFO, WARNING, SUCCESS
    is_read: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class InsightSummary(BaseModel):
    unread_count: int
    total_count: int
    insights: List[InsightOut]
