from datetime import date, datetime, timedelta
from typing import List, Dict, Optional
from sqlalchemy.orm import Session
from sqlalchemy import func
from dateutil.relativedelta import relativedelta
from backend.app.models.transaction import Transaction
from backend.app.schemas.forecast import ForecastPoint, ForecastResponse
from backend.app.services.analytics_service import AnalyticsService

class ForecastService:
    @staticmethod
    def generate_forecast(db: Session, user_id: int, horizon_months: int = 3) -> ForecastResponse:
        if horizon_months not in [3, 6]:
            horizon_months = 3

        ref_date = AnalyticsService.get_latest_transaction_date(db, user_id)
        
        # 1. Fetch past 6 months of historical monthly data
        history_len = 6
        start_month_date = date(ref_date.year, ref_date.month, 1) - relativedelta(months=history_len - 1)

        historical_points: List[ForecastPoint] = []
        hist_incomes: List[float] = []
        hist_expenses: List[float] = []

        running_balance = 0.0
        # Calculate balance prior to history window
        pre_history_inc = db.query(func.coalesce(func.sum(Transaction.amount), 0.0)).filter(
            Transaction.user_id == user_id,
            Transaction.type == "INCOME",
            Transaction.date < start_month_date
        ).scalar()
        pre_history_exp = db.query(func.coalesce(func.sum(Transaction.amount), 0.0)).filter(
            Transaction.user_id == user_id,
            Transaction.type == "EXPENSE",
            Transaction.date < start_month_date
        ).scalar()
        running_balance = pre_history_inc - pre_history_exp

        cur_m = start_month_date
        for _ in range(history_len):
            m_start = cur_m
            if cur_m.month == 12:
                m_end = date(cur_m.year + 1, 1, 1) - timedelta(days=1)
            else:
                m_end = date(cur_m.year, cur_m.month + 1, 1) - timedelta(days=1)

            inc = float(db.query(func.coalesce(func.sum(Transaction.amount), 0.0)).filter(
                Transaction.user_id == user_id,
                Transaction.type == "INCOME",
                Transaction.date >= m_start,
                Transaction.date <= m_end
            ).scalar())

            exp = float(db.query(func.coalesce(func.sum(Transaction.amount), 0.0)).filter(
                Transaction.user_id == user_id,
                Transaction.type == "EXPENSE",
                Transaction.date >= m_start,
                Transaction.date <= m_end
            ).scalar())

            hist_incomes.append(inc)
            hist_expenses.append(exp)
            savings = inc - exp
            running_balance += savings

            historical_points.append(ForecastPoint(
                month_label=m_start.strftime("%b %Y"),
                date=m_start.isoformat(),
                is_forecast=False,
                projected_income=round(inc, 2),
                projected_expenses=round(exp, 2),
                projected_savings=round(savings, 2),
                projected_cumulative_balance=round(running_balance, 2),
                lower_bound_balance=round(running_balance, 2),
                upper_bound_balance=round(running_balance, 2)
            ))
            cur_m = cur_m + relativedelta(months=1)

        # 2. Compute Weighted Moving Average (WMA)
        # Weights for up to 6 months
        raw_weights = [0.05, 0.10, 0.15, 0.20, 0.25, 0.25]
        # Normalize weights to available history length
        w_slice = raw_weights[-len(hist_incomes):]
        w_sum = sum(w_slice)
        norm_weights = [w / w_sum for w in w_slice]

        base_proj_income = sum(i * w for i, w in zip(hist_incomes, norm_weights)) if hist_incomes else 50000.0
        base_proj_expenses = sum(e * w for e, w in zip(hist_expenses, norm_weights)) if hist_expenses else 35000.0

        # 3. Project future months
        forecast_points: List[ForecastPoint] = []
        proj_balance = running_balance
        lower_bal = running_balance
        upper_bal = running_balance

        next_m = date(ref_date.year, ref_date.month, 1) + relativedelta(months=1)
        total_proj_savings = 0.0

        for step in range(1, horizon_months + 1):
            # Apply slight realistic inflation/drift factor (e.g. +0.3% per month on expenses)
            step_income = base_proj_income * (1.0 + (0.002 * step))
            step_expenses = base_proj_expenses * (1.0 + (0.004 * step))
            step_savings = step_income - step_expenses

            total_proj_savings += step_savings
            proj_balance += step_savings

            # Variance expands with time horizon (e.g. 3% per month)
            variance_factor = 0.035 * step
            lower_bal += step_savings * (1.0 - variance_factor)
            upper_bal += step_savings * (1.0 + variance_factor)

            p = ForecastPoint(
                month_label=next_m.strftime("%b %Y"),
                date=next_m.isoformat(),
                is_forecast=True,
                projected_income=round(step_income, 2),
                projected_expenses=round(step_expenses, 2),
                projected_savings=round(step_savings, 2),
                projected_cumulative_balance=round(proj_balance, 2),
                lower_bound_balance=round(lower_bal, 2),
                upper_bound_balance=round(upper_bal, 2)
            )
            forecast_points.append(p)
            next_m = next_m + relativedelta(months=1)

        avg_monthly_savings = total_proj_savings / horizon_months

        return ForecastResponse(
            horizon_months=horizon_months,
            historical_points=historical_points,
            forecast_points=forecast_points,
            all_points=historical_points + forecast_points,
            average_projected_monthly_savings=round(avg_monthly_savings, 2),
            confidence_level="HIGH" if len(hist_incomes) >= 5 else "MODERATE",
            methodology="Deterministic Weighted Moving Average (WMA) on rolling 6-month historical cash flows with cumulative variance bounds."
        )
