from datetime import date, datetime, timedelta
from typing import List, Dict, Optional
from sqlalchemy.orm import Session
from sqlalchemy import desc, func
from backend.app.models.insight import Insight
from backend.app.models.subscription import Subscription
from backend.app.models.goal import FinancialGoal
from backend.app.schemas.insight import InsightOut, InsightSummary
from backend.app.services.analytics_service import AnalyticsService
from backend.app.utils.formatters import format_currency_inr

class InsightsService:
    @staticmethod
    def generate_and_sync_insights(db: Session, user_id: int) -> List[Insight]:
        ref_date = AnalyticsService.get_latest_transaction_date(db, user_id)
        overview = AnalyticsService.get_kpi_overview(db, user_id, ref_date)
        growth_points = AnalyticsService.get_category_growth(db, user_id, ref_date)

        # Clear existing non-user-custom insights to keep it fresh and synchronized
        db.query(Insight).filter(Insight.user_id == user_id).delete()
        new_insights: List[Insight] = []

        # 1. Savings Rate Insight
        cur_sr = overview.savings_rate.current_value
        prev_sr = overview.savings_rate.previous_value
        sr_diff = cur_sr - prev_sr

        if sr_diff >= 3.0:
            new_insights.append(Insight(
                user_id=user_id,
                type="SAVINGS_GROWTH",
                title="Savings Rate Accelerated",
                description=f"Your monthly savings rate increased from {prev_sr:.1f}% to {cur_sr:.1f}% (+{sr_diff:.1f}%), boosting net cash reserves.",
                severity="SUCCESS",
                is_read=False
            ))
        elif sr_diff <= -5.0:
            new_insights.append(Insight(
                user_id=user_id,
                type="SAVINGS_DIP",
                title="Savings Velocity Slipped",
                description=f"Your savings rate dropped from {prev_sr:.1f}% to {cur_sr:.1f}% this cycle due to higher discretionary outflows.",
                severity="WARNING",
                is_read=False
            ))

        # 2. Category Surge Insights
        for g in growth_points:
            if g.growth_rate >= 20.0 and g.current_period >= 3000.0:
                formatted_cur = format_currency_inr(g.current_period)
                new_insights.append(Insight(
                    user_id=user_id,
                    type="CATEGORY_SPIKE",
                    title=f"Elevated {g.category} Outflow",
                    description=f"You spent {g.growth_rate:.1f}% more on {g.category} this cycle ({formatted_cur}) compared to previous month.",
                    severity="WARNING",
                    is_read=False
                ))
                break  # Max 1 high category spike to avoid spam

        # 3. Recurring Subscriptions Overhead Insight
        active_subs = db.query(Subscription).filter(Subscription.user_id == user_id, Subscription.status == "ACTIVE").all()
        monthly_sub_cost = sum(
            s.amount if s.billing_cycle == "MONTHLY" else (s.amount / 12.0 if s.billing_cycle == "YEARLY" else s.amount * 4.33)
            for s in active_subs
        )
        if monthly_sub_cost > 0:
            exp_amt = max(1.0, overview.monthly_expenses.current_value)
            pct_of_exp = (monthly_sub_cost / exp_amt) * 100.0
            formatted_sub = format_currency_inr(monthly_sub_cost)

            sev = "WARNING" if pct_of_exp > 20.0 else "INFO"
            new_insights.append(Insight(
                user_id=user_id,
                type="SUBSCRIPTION_OVERHEAD",
                title="Fixed Subscription Overhead",
                description=f"Your {len(active_subs)} active recurring subscriptions account for {formatted_sub}/month ({pct_of_exp:.1f}% of monthly outflow).",
                severity=sev,
                is_read=False
            ))

        # 4. Financial Goal Milestones
        goals = db.query(FinancialGoal).filter(FinancialGoal.user_id == user_id).all()
        for goal in goals:
            if goal.target_amount > 0:
                pct = (goal.current_amount / goal.target_amount) * 100.0
                if pct >= 75.0 and pct < 100.0:
                    new_insights.append(Insight(
                        user_id=user_id,
                        type="GOAL_PACE",
                        title=f"Goal In Reach: {goal.name}",
                        description=f"You have reached {pct:.1f}% of your '{goal.name}' target ({format_currency_inr(goal.current_amount)} of {format_currency_inr(goal.target_amount)}).",
                        severity="SUCCESS",
                        is_read=False
                    ))
                    break

        for ins in new_insights:
            db.add(ins)
        db.commit()

        return db.query(Insight).filter(Insight.user_id == user_id).order_by(desc(Insight.created_at)).all()

    @staticmethod
    def get_insights_summary(db: Session, user_id: int) -> InsightSummary:
        insights = InsightsService.generate_and_sync_insights(db, user_id)
        unread = sum(1 for i in insights if not i.is_read)
        return InsightSummary(
            unread_count=unread,
            total_count=len(insights),
            insights=[InsightOut.model_validate(i) for i in insights]
        )

    @staticmethod
    def mark_as_read(db: Session, user_id: int, insight_id: int) -> InsightOut:
        ins = db.query(Insight).filter(Insight.id == insight_id, Insight.user_id == user_id).first()
        if ins:
            ins.is_read = True
            db.commit()
            db.refresh(ins)
            return InsightOut.model_validate(ins)
        return None
