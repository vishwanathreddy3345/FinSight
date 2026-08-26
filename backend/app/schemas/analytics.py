from pydantic import BaseModel
from typing import List, Optional, Dict

class KPICard(BaseModel):
    label: str
    current_value: float
    previous_value: float
    change_percentage: float
    trend: str  # "UP", "DOWN", "FLAT"
    is_positive: bool  # Whether this trend is good financially

class DashboardOverview(BaseModel):
    current_balance: KPICard
    monthly_income: KPICard
    monthly_expenses: KPICard
    savings_rate: KPICard

class CashFlowDataPoint(BaseModel):
    date: str  # e.g. "2026-08-01" or "2026-08"
    label: str  # e.g. "Aug 01" or "Aug 2026"
    income: float
    expenses: float
    net_savings: float

class CategorySpendingPoint(BaseModel):
    category: str
    amount: float
    percentage: float
    transaction_count: int

class MerchantSpendingPoint(BaseModel):
    merchant: str
    category: str
    amount: float
    transaction_count: int

class CategoryGrowthPoint(BaseModel):
    category: str
    current_period: float
    previous_period: float
    growth_rate: float

class AnalyticsFullResponse(BaseModel):
    period: str
    overview: DashboardOverview
    cash_flow: List[CashFlowDataPoint]
    categories: List[CategorySpendingPoint]
    top_merchants: List[MerchantSpendingPoint]
    category_growth: List[CategoryGrowthPoint]
    average_transaction_size: float
    recurring_vs_discretionary: Dict[str, float]
