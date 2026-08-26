from pydantic import BaseModel
from typing import List

class ForecastPoint(BaseModel):
    month_label: str  # e.g. "Sep 2026"
    date: str  # e.g. "2026-09-01"
    is_forecast: bool
    projected_income: float
    projected_expenses: float
    projected_savings: float
    projected_cumulative_balance: float
    lower_bound_balance: float
    upper_bound_balance: float

class ForecastResponse(BaseModel):
    horizon_months: int
    historical_points: List[ForecastPoint]
    forecast_points: List[ForecastPoint]
    all_points: List[ForecastPoint]
    average_projected_monthly_savings: float
    confidence_level: str  # "HIGH", "MODERATE"
    methodology: str = "Deterministic Weighted Moving Average (WMA) on rolling 6-month historical cash flows."
