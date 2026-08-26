from pydantic import BaseModel
from typing import List, Dict

class ComponentScore(BaseModel):
    name: str
    key: str
    score: float  # 0 - 100
    weight: float  # e.g. 0.30
    weighted_score: float
    rating: str  # EXCELLENT, GOOD, FAIR, POOR
    explanation: str

class HealthRecommendation(BaseModel):
    title: str
    impact: str  # HIGH, MEDIUM, LOW
    action: str

class HealthScoreOut(BaseModel):
    overall_score: float  # 0 - 100
    rating: str  # EXCELLENT, GOOD, FAIR, POOR
    components: List[ComponentScore]
    recommendations: List[HealthRecommendation]
    summary: str
    disclaimer: str = "FinSight provides educational analytics and is not financial advice."
