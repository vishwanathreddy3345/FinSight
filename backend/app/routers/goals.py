from typing import List
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from backend.app.database import get_db
from backend.app.models.user import User
from backend.app.auth.dependencies import get_current_user
from backend.app.schemas.goal import GoalCreate, GoalUpdate, GoalOut
from backend.app.services.goal_service import GoalService

router = APIRouter(prefix="/goals", tags=["Financial Goals"])

@router.get("", response_model=List[GoalOut])
def list_goals(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return GoalService.list_goals(db, current_user.id)

@router.post("", response_model=GoalOut, status_code=status.HTTP_201_CREATED)
def create_goal(
    goal_in: GoalCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return GoalService.create_goal(db, current_user.id, goal_in)

@router.patch("/{id}", response_model=GoalOut)
def update_goal(
    id: int,
    goal_in: GoalUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return GoalService.update_goal(db, current_user.id, id, goal_in)

@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_goal(
    id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    GoalService.delete_goal(db, current_user.id, id)
    return None
