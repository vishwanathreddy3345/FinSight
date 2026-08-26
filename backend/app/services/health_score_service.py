import math
from datetime import date, datetime, timedelta
from typing import List, Dict, Optional
from sqlalchemy.orm import Session
from sqlalchemy import func
from dateutil.relativedelta import relativedelta
from backend.app.models.transaction import Transaction
from backend.app.models.subscription import Subscription
from backend.app.schemas.health_score import ComponentScore, HealthRecommendation, HealthScoreOut
from backend.app.services.analytics_service import AnalyticsService

class HealthScoreService:
    @staticmethod
    def calculate_health_score(db: Session, user_id: int) -> HealthScoreOut:
        ref_date = AnalyticsService.get_latest_transaction_date(db, user_id)
        overview = AnalyticsService.get_kpi_overview(db, user_id, ref_date)

        monthly_income = max(0.0, overview.monthly_income.current_value)
        monthly_expenses = max(0.0, overview.monthly_expenses.current_value)
        current_balance = overview.current_balance.current_value
        savings_rate = overview.savings_rate.current_value

        # 1. Savings Score (Weight: 30%)
        if monthly_income == 0:
            savings_score = 50.0
            savings_exp = "No regular income recorded for the current cycle."
        elif savings_rate >= 30.0:
            savings_score = 100.0
            savings_exp = f"Outstanding savings rate of {savings_rate:.1f}% exceeds the recommended 20% benchmark."
        elif savings_rate >= 20.0:
            savings_score = 85.0 + (savings_rate - 20.0) * 1.5
            savings_exp = f"Healthy savings rate of {savings_rate:.1f}% meets institutional guidelines."
        elif savings_rate >= 10.0:
            savings_score = 65.0 + (savings_rate - 10.0) * 2.0
            savings_exp = f"Moderate savings rate of {savings_rate:.1f}%. Aiming for 20% will build long-term wealth faster."
        elif savings_rate >= 0.0:
            savings_score = 40.0 + savings_rate * 2.5
            savings_exp = f"Low savings rate of {savings_rate:.1f}%. High spending leaves little buffer for investments."
        else:
            savings_score = max(10.0, 40.0 + savings_rate)
            savings_exp = f"Negative cash flow this cycle ({savings_rate:.1f}%). Expenses exceed income."

        # 2. Debt / Expense Coverage (Weight: 20%)
        if monthly_income == 0:
            debt_score = 50.0
            debt_exp = "Income data insufficient for burn rate calculation."
        else:
            exp_ratio = monthly_expenses / monthly_income
            if exp_ratio <= 0.50:
                debt_score = 100.0
                debt_exp = f"Low monthly expense burn ({exp_ratio * 100:.1f}% of income) provides massive discretionary buffer."
            elif exp_ratio <= 0.70:
                debt_score = 85.0 - (exp_ratio - 0.50) * 75.0
                debt_exp = f"Expenses account for {exp_ratio * 100:.1f}% of income, well within safe limits."
            elif exp_ratio <= 0.90:
                debt_score = 70.0 - (exp_ratio - 0.70) * 150.0
                debt_exp = f"Expenses take {exp_ratio * 100:.1f}% of earnings, leaving tight room for shocks."
            else:
                debt_score = max(15.0, 40.0 - (exp_ratio - 0.90) * 100.0)
                debt_exp = f"Heavy expense burn ({exp_ratio * 100:.1f}% of income). High risk of debt accumulation."

        # 3. Emergency Fund (Weight: 20%)
        effective_exp = max(monthly_expenses, 5000.0)
        months_covered = current_balance / effective_exp if current_balance > 0 else 0.0

        if months_covered >= 6.0:
            emergency_score = 100.0
            emergency_exp = f"Robust emergency reserve of {months_covered:.1f} months of expenses."
        elif months_covered >= 3.0:
            emergency_score = 75.0 + (months_covered - 3.0) * 8.33
            emergency_exp = f"Adequate emergency reserve covering {months_covered:.1f} months. Target is 6 months."
        elif months_covered >= 1.0:
            emergency_score = 45.0 + (months_covered - 1.0) * 15.0
            emergency_exp = f"Limited liquidity covering only {months_covered:.1f} months of expenses."
        else:
            emergency_score = max(10.0, months_covered * 45.0)
            emergency_exp = "Critical: Liquid reserves cover less than 1 month of essential expenses."

        # 4. Spending Stability (Weight: 20%)
        # Check last 4 months expenses
        past_expenses = []
        for i in range(4):
            m_dt = ref_date - relativedelta(months=i)
            m_st = date(m_dt.year, m_dt.month, 1)
            if m_dt.month == 12:
                m_en = date(m_dt.year + 1, 1, 1) - timedelta(days=1)
            else:
                m_en = date(m_dt.year, m_dt.month + 1, 1) - timedelta(days=1)

            m_exp = db.query(func.coalesce(func.sum(Transaction.amount), 0.0)).filter(
                Transaction.user_id == user_id,
                Transaction.type == "EXPENSE",
                Transaction.date >= m_st,
                Transaction.date <= m_en
            ).scalar()
            if m_exp > 0:
                past_expenses.append(m_exp)

        if len(past_expenses) >= 2:
            mean_exp = sum(past_expenses) / len(past_expenses)
            variance = sum((x - mean_exp) ** 2 for x in past_expenses) / len(past_expenses)
            std_dev = math.sqrt(variance)
            cv = std_dev / mean_exp if mean_exp > 0 else 0.0

            if cv <= 0.10:
                stability_score = 100.0
                stability_exp = "Exceptional spending stability month-over-month (low volatility)."
            elif cv <= 0.25:
                stability_score = 85.0 - (cv - 0.10) * 100.0
                stability_exp = "Good spending consistency with predictable monthly outflows."
            elif cv <= 0.45:
                stability_score = 70.0 - (cv - 0.25) * 120.0
                stability_exp = "Moderate spending variance observed across recent billing cycles."
            else:
                stability_score = max(20.0, 40.0 - (cv - 0.45) * 50.0)
                stability_exp = "High spending volatility. Unpredictable peaks occur frequently."
        else:
            stability_score = 75.0
            stability_exp = "Spending stability based on current historical baseline."

        # 5. Recurring Commitments (Weight: 10%)
        active_subs = db.query(Subscription).filter(Subscription.user_id == user_id, Subscription.status == "ACTIVE").all()
        recurring_monthly = sum(
            s.amount if s.billing_cycle == "MONTHLY" else (s.amount / 12.0 if s.billing_cycle == "YEARLY" else (s.amount * 52.0 / 12.0))
            for s in active_subs
        )

        rec_ratio = recurring_monthly / max(monthly_expenses, 1.0)
        if rec_ratio <= 0.10:
            recurring_score = 100.0
            recurring_exp = f"Low fixed subscription overhead ({rec_ratio * 100:.1f}% of total expenses)."
        elif rec_ratio <= 0.20:
            recurring_score = 85.0 - (rec_ratio - 0.10) * 150.0
            recurring_exp = f"Moderate recurring overhead ({rec_ratio * 100:.1f}% of monthly expenses)."
        elif rec_ratio <= 0.35:
            recurring_score = 70.0 - (rec_ratio - 0.20) * 200.0
            recurring_exp = f"High subscription load ({rec_ratio * 100:.1f}% of expenses) restricting flexibility."
        else:
            recurring_score = max(20.0, 40.0 - (rec_ratio - 0.35) * 100.0)
            recurring_exp = f"Heavy recurring commitments ({rec_ratio * 100:.1f}% of expenses). Consider auditing subscriptions."

        # Build components
        components = [
            ComponentScore(
                name="Savings Rate",
                key="savings",
                score=round(savings_score, 1),
                weight=0.30,
                weighted_score=round(savings_score * 0.30, 1),
                rating="EXCELLENT" if savings_score >= 80 else ("GOOD" if savings_score >= 65 else ("FAIR" if savings_score >= 45 else "POOR")),
                explanation=savings_exp
            ),
            ComponentScore(
                name="Debt & Expense Coverage",
                key="debt",
                score=round(debt_score, 1),
                weight=0.20,
                weighted_score=round(debt_score * 0.20, 1),
                rating="EXCELLENT" if debt_score >= 80 else ("GOOD" if debt_score >= 65 else ("FAIR" if debt_score >= 45 else "POOR")),
                explanation=debt_exp
            ),
            ComponentScore(
                name="Emergency Fund",
                key="emergency",
                score=round(emergency_score, 1),
                weight=0.20,
                weighted_score=round(emergency_score * 0.20, 1),
                rating="EXCELLENT" if emergency_score >= 80 else ("GOOD" if emergency_score >= 65 else ("FAIR" if emergency_score >= 45 else "POOR")),
                explanation=emergency_exp
            ),
            ComponentScore(
                name="Spending Stability",
                key="stability",
                score=round(stability_score, 1),
                weight=0.20,
                weighted_score=round(stability_score * 0.20, 1),
                rating="EXCELLENT" if stability_score >= 80 else ("GOOD" if stability_score >= 65 else ("FAIR" if stability_score >= 45 else "POOR")),
                explanation=stability_exp
            ),
            ComponentScore(
                name="Recurring Commitments",
                key="recurring",
                score=round(recurring_score, 1),
                weight=0.10,
                weighted_score=round(recurring_score * 0.10, 1),
                rating="EXCELLENT" if recurring_score >= 80 else ("GOOD" if recurring_score >= 65 else ("FAIR" if recurring_score >= 45 else "POOR")),
                explanation=recurring_exp
            ),
        ]

        overall = sum(c.weighted_score for c in components)
        overall = min(100.0, max(0.0, round(overall, 1)))

        overall_rating = "EXCELLENT" if overall >= 80 else ("GOOD" if overall >= 65 else ("FAIR" if overall >= 45 else "POOR"))

        # Recommendations
        recommendations = []
        if emergency_score < 75:
            recommendations.append(HealthRecommendation(
                title="Build 6-Month Emergency Cushion",
                impact="HIGH",
                action=f"Increase liquid savings to cover at least 6 months of expenses (currently {months_covered:.1f} months)."
            ))
        if savings_score < 75:
            recommendations.append(HealthRecommendation(
                title="Optimize Monthly Savings Velocity",
                impact="HIGH",
                action="Allocate at least 20% of net monthly income automatically on payday to investments or savings."
            ))
        if recurring_score < 75:
            recommendations.append(HealthRecommendation(
                title="Audit Recurring Subscriptions",
                impact="MEDIUM",
                action=f"Recurring payments take {rec_ratio * 100:.1f}% of expenses. Cancel unused digital memberships to reduce fixed overhead."
            ))
        if stability_score < 75:
            recommendations.append(HealthRecommendation(
                title="Smooth Out Spiky Discretionary Outflows",
                impact="LOW",
                action="Set category spending guardrails for shopping and entertainment to prevent sudden budget spikes."
            ))

        if not recommendations:
            recommendations.append(HealthRecommendation(
                title="Maintain Current Capital Discipline",
                impact="LOW",
                action="Your financial metrics are top-tier. Consider channeling excess cash flow into long-term compounding assets."
            ))

        summary = f"Your FinSight Financial Health Score is {overall:.0f}/100 ({overall_rating}). "
        if overall >= 80:
            summary += "Your finances reflect strong disciplined savings, balanced burn rate, and solid buffers."
        elif overall >= 65:
            summary += "You have a solid financial foundation with opportunities to optimize emergency reserves and fixed overhead."
        else:
            summary += "Action is needed to strengthen cash reserves, curtail discretionary spending spikes, and boost net savings."

        return HealthScoreOut(
            overall_score=overall,
            rating=overall_rating,
            components=components,
            recommendations=recommendations,
            summary=summary,
            disclaimer="FinSight provides educational analytics and is not financial advice."
        )
