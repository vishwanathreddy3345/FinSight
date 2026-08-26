from backend.app.schemas.common import ErrorDetail, ErrorResponse, PaginatedResponse
from backend.app.schemas.auth import UserRegister, UserLogin, Token, UserOut
from backend.app.schemas.transaction import (
    TransactionCreate, TransactionUpdate, TransactionOut,
    CategorySuggestionRequest, CategorySuggestionResponse
)
from backend.app.schemas.analytics import (
    KPICard, DashboardOverview, CashFlowDataPoint, CategorySpendingPoint,
    MerchantSpendingPoint, CategoryGrowthPoint, AnalyticsFullResponse
)
from backend.app.schemas.subscription import (
    SubscriptionCreate, SubscriptionUpdate, SubscriptionOut,
    DuplicateAlert, SubscriptionSummary
)
from backend.app.schemas.goal import GoalCreate, GoalUpdate, GoalOut
from backend.app.schemas.investment import (
    InvestmentCreate, InvestmentUpdate, InvestmentOut,
    AssetAllocationPoint, PortfolioSummary
)
from backend.app.schemas.health_score import ComponentScore, HealthRecommendation, HealthScoreOut
from backend.app.schemas.forecast import ForecastPoint, ForecastResponse
from backend.app.schemas.anomaly import AnomalyOut, AnomalySummary
from backend.app.schemas.insight import InsightOut, InsightSummary
from backend.app.schemas.copilot import CopilotQueryRequest, CopilotQueryResponse, CopilotMetricCard

__all__ = [
    "ErrorDetail", "ErrorResponse", "PaginatedResponse",
    "UserRegister", "UserLogin", "Token", "UserOut",
    "TransactionCreate", "TransactionUpdate", "TransactionOut",
    "CategorySuggestionRequest", "CategorySuggestionResponse",
    "KPICard", "DashboardOverview", "CashFlowDataPoint", "CategorySpendingPoint",
    "MerchantSpendingPoint", "CategoryGrowthPoint", "AnalyticsFullResponse",
    "SubscriptionCreate", "SubscriptionUpdate", "SubscriptionOut",
    "DuplicateAlert", "SubscriptionSummary",
    "GoalCreate", "GoalUpdate", "GoalOut",
    "InvestmentCreate", "InvestmentUpdate", "InvestmentOut",
    "AssetAllocationPoint", "PortfolioSummary",
    "ComponentScore", "HealthRecommendation", "HealthScoreOut",
    "ForecastPoint", "ForecastResponse",
    "AnomalyOut", "AnomalySummary",
    "InsightOut", "InsightSummary",
    "CopilotQueryRequest", "CopilotQueryResponse", "CopilotMetricCard"
]
