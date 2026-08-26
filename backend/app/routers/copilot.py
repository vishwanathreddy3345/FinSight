from typing import Optional
from fastapi import APIRouter, Depends, Query, Body
from sqlalchemy.orm import Session
from backend.app.database import get_db
from backend.app.models.user import User
from backend.app.auth.dependencies import get_current_user
from backend.app.schemas.copilot import CopilotQueryRequest, CopilotQueryResponse
from backend.app.services.copilot_service import CopilotService

router = APIRouter(prefix="/copilot", tags=["Financial Copilot"])

@router.get("/query", response_model=CopilotQueryResponse)
def query_copilot_get(
    q: str = Query(..., min_length=1, description="Financial natural language question"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return CopilotService.answer_query(db, current_user.id, q)

@router.post("/query", response_model=CopilotQueryResponse)
def query_copilot_post(
    req: CopilotQueryRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return CopilotService.answer_query(db, current_user.id, req.query)
