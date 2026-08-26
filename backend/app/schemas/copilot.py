from pydantic import BaseModel
from typing import Optional, List, Dict, Any

class CopilotQueryRequest(BaseModel):
    query: str

class CopilotMetricCard(BaseModel):
    title: str
    value: str
    subtitle: Optional[str] = None
    trend: Optional[str] = None

class CopilotQueryResponse(BaseModel):
    query: str
    intent: str
    answer: str
    direct_metrics: List[CopilotMetricCard] = []
    data_table: Optional[List[Dict[str, Any]]] = None
    suggested_followups: List[str] = []
    confidence: float = 1.0
