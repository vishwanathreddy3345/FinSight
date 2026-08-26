from backend.app.routers.auth import router as auth_router
from backend.app.routers.transactions import router as transactions_router
from backend.app.routers.analytics import router as analytics_router
from backend.app.routers.subscriptions import router as subscriptions_router
from backend.app.routers.goals import router as goals_router
from backend.app.routers.investments import router as investments_router
from backend.app.routers.health_score import router as health_score_router
from backend.app.routers.forecast import router as forecast_router
from backend.app.routers.anomalies import router as anomalies_router
from backend.app.routers.insights import router as insights_router
from backend.app.routers.copilot import router as copilot_router

__all__ = [
    "auth_router",
    "transactions_router",
    "analytics_router",
    "subscriptions_router",
    "goals_router",
    "investments_router",
    "health_score_router",
    "forecast_router",
    "anomalies_router",
    "insights_router",
    "copilot_router"
]
