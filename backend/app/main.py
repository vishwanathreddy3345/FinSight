from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from backend.app.config import settings
from backend.app.database import engine, Base
from backend.app.utils.exceptions import AppException
from backend.app.routers import (
    auth_router,
    transactions_router,
    analytics_router,
    subscriptions_router,
    goals_router,
    investments_router,
    health_score_router,
    forecast_router,
    anomalies_router,
    insights_router,
    copilot_router
)

# Auto-create tables on startup
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="FINsight API",
    description="Personal Financial Intelligence Platform - Production SaaS API",
    version="1.0.0"
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Custom Exception Handler for AppException
@app.exception_handler(AppException)
async def app_exception_handler(request: Request, exc: AppException):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": {
                "code": exc.code,
                "message": exc.message
            }
        }
    )

# Custom Exception Handler for RequestValidationError
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    errors = exc.errors()
    msg = errors[0].get("msg", "Invalid input parameters") if errors else "Validation failed"
    loc = errors[0].get("loc", []) if errors else []
    field_name = loc[-1] if loc else "input"
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "error": {
                "code": "VALIDATION_ERROR",
                "message": f"{field_name}: {msg}"
            }
        }
    )

# Custom Exception Handler for Generic Unhandled Exceptions
@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": {
                "code": "INTERNAL_SERVER_ERROR",
                "message": "An unexpected error occurred. Please try again later."
            }
        }
    )

# Root endpoints
@app.get("/", tags=["System"])
def root():
    return {
        "app": "FINsight",
        "tagline": "Personal Financial Intelligence Platform",
        "version": "1.0.0",
        "status": "operational",
        "api_docs": "/docs"
    }

@app.get("/health", tags=["System"])
def health():
    return {"status": "healthy", "database": "connected"}

# Mount API v1 Routers
api_v1_prefix = "/api/v1"
app.include_router(auth_router, prefix=api_v1_prefix)
app.include_router(transactions_router, prefix=api_v1_prefix)
app.include_router(analytics_router, prefix=api_v1_prefix)
app.include_router(subscriptions_router, prefix=api_v1_prefix)
app.include_router(goals_router, prefix=api_v1_prefix)
app.include_router(investments_router, prefix=api_v1_prefix)
app.include_router(health_score_router, prefix=api_v1_prefix)
app.include_router(forecast_router, prefix=api_v1_prefix)
app.include_router(anomalies_router, prefix=api_v1_prefix)
app.include_router(insights_router, prefix=api_v1_prefix)
app.include_router(copilot_router, prefix=api_v1_prefix)
