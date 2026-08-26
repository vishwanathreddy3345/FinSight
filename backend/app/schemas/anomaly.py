from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Optional, List
from backend.app.schemas.transaction import TransactionOut

class AnomalyOut(BaseModel):
    id: int
    user_id: int
    transaction_id: Optional[int] = None
    reason: str
    severity: str  # LOW, MEDIUM, HIGH
    confidence_score: float
    created_at: datetime
    transaction: Optional[TransactionOut] = None

    model_config = ConfigDict(from_attributes=True)

class AnomalySummary(BaseModel):
    total_anomalies: int
    high_severity_count: int
    medium_severity_count: int
    low_severity_count: int
    items: List[AnomalyOut]
