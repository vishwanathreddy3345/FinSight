from datetime import date, datetime
from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import desc, asc
from backend.app.models.goal import FinancialGoal
from backend.app.schemas.goal import GoalCreate, GoalUpdate, GoalOut
from backend.app.utils.exceptions import EntityNotFoundException, ForbiddenException

class GoalService:
    @staticmethod
    def _enrich_goal(goal: FinancialGoal) -> GoalOut:
        today = date.today()
        target_amt = float(goal.target_amount)
        current_amt = float(goal.current_amount)
        target_dt = goal.target_date

        progress_pct = round((current_amt / target_amt * 100.0), 1) if target_amt > 0 else 0.0
        remaining_amt = max(0.0, round(target_amt - current_amt, 2))
        days_left = (target_dt - today).days

        if current_amt >= target_amt:
            status = "COMPLETED"
            monthly_contrib = 0.0
            days_left = max(0, days_left)
        elif days_left < 0:
            status = "EXPIRED"
            monthly_contrib = remaining_amt
            days_left = 0
        else:
            months_left = max(0.5, days_left / 30.4375)
            monthly_contrib = round(remaining_amt / months_left, 2)
            # Compare progress to time elapsed
            created_d = goal.created_at.date() if goal.created_at else today
            total_days = max(1, (target_dt - created_d).days)
            elapsed_days = max(0, (today - created_d).days)
            expected_pct = (elapsed_days / total_days) * 100.0

            if progress_pct >= (expected_pct - 10.0):
                status = "ON_TRACK"
            else:
                status = "BEHIND"

        return GoalOut(
            id=goal.id,
            user_id=goal.user_id,
            name=goal.name,
            target_amount=target_amt,
            current_amount=current_amt,
            target_date=goal.target_date,
            category=goal.category,
            progress_percentage=min(100.0, progress_pct),
            remaining_amount=remaining_amt,
            days_remaining=days_left,
            required_monthly_contribution=monthly_contrib,
            status=status,
            created_at=goal.created_at,
            updated_at=goal.updated_at
        )

    @staticmethod
    def create_goal(db: Session, user_id: int, goal_in: GoalCreate) -> GoalOut:
        goal = FinancialGoal(
            user_id=user_id,
            name=goal_in.name.strip(),
            target_amount=round(float(goal_in.target_amount), 2),
            current_amount=round(float(goal_in.current_amount), 2),
            target_date=goal_in.target_date,
            category=goal_in.category.strip()
        )
        db.add(goal)
        db.commit()
        db.refresh(goal)
        return GoalService._enrich_goal(goal)

    @staticmethod
    def get_goal(db: Session, user_id: int, goal_id: int) -> FinancialGoal:
        goal = db.query(FinancialGoal).filter(FinancialGoal.id == goal_id).first()
        if not goal:
            raise EntityNotFoundException("FinancialGoal", goal_id)
        if goal.user_id != user_id:
            raise ForbiddenException("You do not have permission to access this goal.")
        return goal

    @staticmethod
    def update_goal(db: Session, user_id: int, goal_id: int, goal_in: GoalUpdate) -> GoalOut:
        goal = GoalService.get_goal(db, user_id, goal_id)
        
        update_data = goal_in.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            if value is not None:
                if field in ["target_amount", "current_amount"]:
                    setattr(goal, field, round(float(value), 2))
                elif isinstance(value, str):
                    setattr(goal, field, value.strip())
                else:
                    setattr(goal, field, value)

        db.commit()
        db.refresh(goal)
        return GoalService._enrich_goal(goal)

    @staticmethod
    def delete_goal(db: Session, user_id: int, goal_id: int) -> None:
        goal = GoalService.get_goal(db, user_id, goal_id)
        db.delete(goal)
        db.commit()

    @staticmethod
    def list_goals(db: Session, user_id: int) -> List[GoalOut]:
        goals = db.query(FinancialGoal).filter(FinancialGoal.user_id == user_id).order_by(asc(FinancialGoal.target_date)).all()
        return [GoalService._enrich_goal(g) for g in goals]
