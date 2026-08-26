import re
from datetime import date
from typing import Dict, Any, List
from sqlalchemy.orm import Session
from backend.app.schemas.copilot import CopilotQueryResponse, CopilotMetricCard
from backend.app.services.analytics_service import AnalyticsService
from backend.app.services.subscription_service import SubscriptionService
from backend.app.services.goal_service import GoalService
from backend.app.services.health_score_service import HealthScoreService
from backend.app.services.anomaly_service import AnomalyService
from backend.app.services.forecast_service import ForecastService
from backend.app.utils.formatters import format_currency_inr

class CopilotService:
    @staticmethod
    def answer_query(db: Session, user_id: int, raw_query: str) -> CopilotQueryResponse:
        q = raw_query.lower().strip()
        ref_date = AnalyticsService.get_latest_transaction_date(db, user_id)
        overview = AnalyticsService.get_kpi_overview(db, user_id, ref_date)

        # 1. SPENDING THIS MONTH
        if any(k in q for k in ["spend this month", "spent this month", "monthly spend", "monthly expense", "how much did i spend"]):
            exp = overview.monthly_expenses.current_value
            prev_exp = overview.monthly_expenses.previous_value
            change = overview.monthly_expenses.change_percentage
            trend = overview.monthly_expenses.trend

            trend_text = f"an increase of {change:.1f}%" if trend == "UP" else f"a decrease of {change:.1f}%"
            answer = (
                f"You have spent **{format_currency_inr(exp)}** in the current billing cycle. "
                f"This represents {trend_text} compared to previous month ({format_currency_inr(prev_exp)})."
            )

            metrics = [
                CopilotMetricCard(title="Current Monthly Expenses", value=format_currency_inr(exp), subtitle=f"{trend} {change:.1f}% vs last month", trend=trend),
                CopilotMetricCard(title="Previous Month Expenses", value=format_currency_inr(prev_exp), subtitle="Baseline", trend=None),
            ]

            cats = AnalyticsService.get_category_spending(db, user_id, period="monthly", ref_date=ref_date)
            table_data = [{"Category": c.category, "Amount": format_currency_inr(c.amount), "Share": f"{c.percentage:.1f}%"} for c in cats[:5]]

            return CopilotQueryResponse(
                query=raw_query,
                intent="MONTHLY_SPENDING",
                answer=answer,
                direct_metrics=metrics,
                data_table=table_data,
                suggested_followups=[
                    "What are my biggest expenses?",
                    "Which category increased the most?",
                    "How much am I saving?"
                ]
            )

        # 2. BIGGEST EXPENSES / TOP MERCHANTS
        elif any(k in q for k in ["biggest expense", "top expense", "largest expense", "top merchant", "where is my money going"]):
            merchants = AnalyticsService.get_top_merchants(db, user_id, limit=5, ref_date=ref_date)
            cats = AnalyticsService.get_category_spending(db, user_id, period="monthly", ref_date=ref_date)

            top_cat = cats[0] if cats else None
            top_merch = merchants[0] if merchants else None

            answer = "Here are your largest expense drivers based on recent transaction records. "
            if top_cat:
                answer += f"Your top spending category is **{top_cat.category}** ({format_currency_inr(top_cat.amount)}, {top_cat.percentage:.1f}% of total). "
            if top_merch:
                answer += f"Your highest individual merchant spend was with **{top_merch.merchant}** ({format_currency_inr(top_merch.amount)})."

            metrics = [
                CopilotMetricCard(title="Top Category", value=top_cat.category if top_cat else "N/A", subtitle=format_currency_inr(top_cat.amount) if top_cat else ""),
                CopilotMetricCard(title="Top Merchant", value=top_merch.merchant if top_merch else "N/A", subtitle=format_currency_inr(top_merch.amount) if top_merch else "")
            ]

            table_data = [{"Merchant": m.merchant, "Category": m.category, "Total Spent": format_currency_inr(m.amount), "Transactions": str(m.transaction_count)} for m in merchants]

            return CopilotQueryResponse(
                query=raw_query,
                intent="BIGGEST_EXPENSES",
                answer=answer,
                direct_metrics=metrics,
                data_table=table_data,
                suggested_followups=[
                    "Which subscriptions cost me the most?",
                    "Which category increased the most?",
                    "How much did I spend this month?"
                ]
            )

        # 3. SUBSCRIPTIONS COST
        elif any(k in q for k in ["subscription", "recurring", "netflix", "memberships", "recurring cost"]):
            sub_summary = SubscriptionService.get_subscription_summary(db, user_id)
            subs = SubscriptionService.list_subscriptions(db, user_id, status="ACTIVE")

            answer = (
                f"You currently have **{sub_summary.active_count} active subscriptions** costing "
                f"**{format_currency_inr(sub_summary.total_monthly_cost)} per month** "
                f"({format_currency_inr(sub_summary.total_yearly_cost)} annually). "
            )
            if sub_summary.potential_duplicates:
                answer += f"⚠️ **Attention**: FinSight identified {len(sub_summary.potential_duplicates)} potential duplicate subscription(s)."

            metrics = [
                CopilotMetricCard(title="Monthly Subscriptions", value=format_currency_inr(sub_summary.total_monthly_cost), subtitle=f"{sub_summary.active_count} active services"),
                CopilotMetricCard(title="Yearly Subscription Cost", value=format_currency_inr(sub_summary.total_yearly_cost), subtitle="Annualized commitment")
            ]

            sorted_subs = sorted(subs, key=lambda s: s.amount if s.billing_cycle == "MONTHLY" else (s.amount / 12.0), reverse=True)
            table_data = [{"Service": s.merchant, "Amount": format_currency_inr(s.amount), "Cycle": s.billing_cycle, "Next Due": s.next_billing_date.strftime("%b %d, %Y")} for s in sorted_subs[:5]]

            return CopilotQueryResponse(
                query=raw_query,
                intent="SUBSCRIPTIONS",
                answer=answer,
                direct_metrics=metrics,
                data_table=table_data,
                suggested_followups=[
                    "What are my biggest expenses?",
                    "What is my current financial health score?",
                    "How much am I saving?"
                ]
            )

        # 4. SAVINGS RATE & SAVINGS
        elif any(k in q for k in ["saving", "savings rate", "how much am i saving", "net savings", "cash flow"]):
            sr = overview.savings_rate.current_value
            inc = overview.monthly_income.current_value
            exp = overview.monthly_expenses.current_value
            net = inc - exp

            status_desc = "excellent (above 20%)" if sr >= 20.0 else ("moderate" if sr >= 10.0 else "low")
            answer = (
                f"Your current savings rate is **{sr:.1f}%** ({status_desc}). "
                f"From total earnings of **{format_currency_inr(inc)}**, you saved **{format_currency_inr(net)}** "
                f"after **{format_currency_inr(exp)}** in expenses."
            )

            metrics = [
                CopilotMetricCard(title="Savings Rate", value=f"{sr:.1f}%", subtitle="Target: >20%", trend=overview.savings_rate.trend),
                CopilotMetricCard(title="Net Monthly Savings", value=format_currency_inr(net), subtitle="Current cycle retained"),
                CopilotMetricCard(title="Current Liquid Balance", value=format_currency_inr(overview.current_balance.current_value), subtitle="Total net reserves")
            ]

            return CopilotQueryResponse(
                query=raw_query,
                intent="SAVINGS_OVERVIEW",
                answer=answer,
                direct_metrics=metrics,
                data_table=None,
                suggested_followups=[
                    "What is my current financial health score?",
                    "How much do I need to save monthly for my goal?",
                    "Forecast my finances"
                ]
            )

        # 5. CATEGORY INCREASE / MoM GROWTH
        elif any(k in q for k in ["category increase", "increased the most", "spending surge", "growth", "category change"]):
            growths = AnalyticsService.get_category_growth(db, user_id, ref_date=ref_date)
            top_increase = max(growths, key=lambda g: g.growth_rate) if growths else None

            if top_increase and top_increase.growth_rate > 0:
                answer = (
                    f"The category with the largest spend acceleration is **{top_increase.category}**, "
                    f"which surged by **+{top_increase.growth_rate:.1f}%** "
                    f"({format_currency_inr(top_increase.current_period)} vs {format_currency_inr(top_increase.previous_period)} previously)."
                )
            else:
                answer = "Your category spending remained stable with no drastic surges across billing periods."

            metrics = [
                CopilotMetricCard(title="Fastest Growing Category", value=top_increase.category if top_increase else "None", subtitle=f"+{top_increase.growth_rate:.1f}%" if top_increase else "0%"),
                CopilotMetricCard(title="Current Outflow", value=format_currency_inr(top_increase.current_period) if top_increase else "₹0", subtitle="This cycle")
            ]

            table_data = [{"Category": g.category, "Current Month": format_currency_inr(g.current_period), "Previous Month": format_currency_inr(g.previous_period), "Growth": f"{g.growth_rate:+.1f}%"} for g in growths[:6]]

            return CopilotQueryResponse(
                query=raw_query,
                intent="CATEGORY_GROWTH",
                answer=answer,
                direct_metrics=metrics,
                data_table=table_data,
                suggested_followups=[
                    "What anomalies or alerts do I have?",
                    "What are my biggest expenses?",
                    "How much did I spend this month?"
                ]
            )

        # 6. FINANCIAL HEALTH SCORE
        elif any(k in q for k in ["health score", "financial health", "score", "how financially healthy"]):
            health = HealthScoreService.calculate_health_score(db, user_id)

            answer = (
                f"Your FinSight Financial Health Score is **{health.overall_score:.0f} / 100** ({health.rating}). "
                f"{health.summary} "
                f"Key area to monitor: {health.recommendations[0].action if health.recommendations else 'Maintain current trajectory'}."
            )

            metrics = [
                CopilotMetricCard(title="Overall Health Score", value=f"{health.overall_score:.0f}/100", subtitle=health.rating),
                CopilotMetricCard(title="Savings Pillar", value=f"{health.components[0].score:.0f}/100", subtitle=health.components[0].rating),
                CopilotMetricCard(title="Emergency Fund", value=f"{health.components[2].score:.0f}/100", subtitle=health.components[2].rating),
            ]

            table_data = [{"Pillar": c.name, "Score": f"{c.score:.0f}/100", "Weight": f"{int(c.weight*100)}%", "Rating": c.rating, "Status": c.explanation} for c in health.components]

            return CopilotQueryResponse(
                query=raw_query,
                intent="HEALTH_SCORE",
                answer=answer,
                direct_metrics=metrics,
                data_table=table_data,
                suggested_followups=[
                    "How much do I need to save monthly for my goal?",
                    "How much am I saving?",
                    "What anomalies or alerts do I have?"
                ]
            )

        # 7. GOALS / REQUIRED MONTHLY CONTRIBUTION
        elif any(k in q for k in ["goal", "goals", "save monthly for my goal", "target amount", "emergency fund goal"]):
            goals = GoalService.list_goals(db, user_id)

            if not goals:
                answer = "You do not have any active financial goals set up yet. Create a goal in the Goals section to track monthly targets!"
                metrics = []
                table_data = None
            else:
                total_monthly_required = sum(g.required_monthly_contribution for g in goals if g.status != "COMPLETED")
                answer = (
                    f"You have **{len(goals)} financial goals** requiring a combined monthly contribution of "
                    f"**{format_currency_inr(total_monthly_required)}/month** to stay on schedule."
                )

                metrics = [
                    CopilotMetricCard(title="Total Goals", value=str(len(goals)), subtitle=f"{sum(1 for g in goals if g.status == 'COMPLETED')} completed"),
                    CopilotMetricCard(title="Monthly Target Required", value=format_currency_inr(total_monthly_required), subtitle="Across active goals")
                ]

                table_data = [{"Goal Name": g.name, "Progress": f"{g.progress_percentage:.1f}%", "Saved": format_currency_inr(g.current_amount), "Target": format_currency_inr(g.target_amount), "Monthly Req": format_currency_inr(g.required_monthly_contribution), "Status": g.status} for g in goals]

            return CopilotQueryResponse(
                query=raw_query,
                intent="GOALS_SUMMARY",
                answer=answer,
                direct_metrics=metrics,
                data_table=table_data,
                suggested_followups=[
                    "What is my current financial health score?",
                    "Forecast my finances",
                    "How much am I saving?"
                ]
            )

        # 8. ANOMALIES / ALERTS
        elif any(k in q for k in ["anomaly", "anomalies", "alert", "alerts", "unusual", "attention"]):
            summary = AnomalyService.get_anomaly_summary(db, user_id)

            if summary.total_anomalies == 0:
                answer = "Great news! No unusual spending anomalies or statistical outliers were detected in your recent transactions."
                metrics = [CopilotMetricCard(title="Anomalies", value="0", subtitle="All clear")]
                table_data = None
            else:
                answer = (
                    f"FinSight detected **{summary.total_anomalies} unusual transaction patterns** "
                    f"({summary.high_severity_count} High severity, {summary.medium_severity_count} Medium severity) "
                    f"where amounts significantly deviated from your historical norms."
                )

                metrics = [
                    CopilotMetricCard(title="Total Outliers", value=str(summary.total_anomalies), subtitle=f"{summary.high_severity_count} High Severity"),
                    CopilotMetricCard(title="Confidence Rating", value="95%", subtitle="Deterministic Z-score")
                ]

                table_data = [{"Date": a.transaction.date.strftime("%b %d, %Y") if a.transaction else "N/A", "Merchant": a.transaction.merchant if a.transaction else "N/A", "Amount": format_currency_inr(a.transaction.amount) if a.transaction else "N/A", "Severity": a.severity, "Reason": a.reason} for a in summary.items[:5]]

            return CopilotQueryResponse(
                query=raw_query,
                intent="ANOMALY_INSPECTION",
                answer=answer,
                direct_metrics=metrics,
                data_table=table_data,
                suggested_followups=[
                    "What are my biggest expenses?",
                    "Which category increased the most?",
                    "How much did I spend this month?"
                ]
            )

        # 9. FORECAST
        elif any(k in q for k in ["forecast", "future", "project", "projection", "balance in 3 months", "coming months"]):
            fc = ForecastService.generate_forecast(db, user_id, horizon_months=3)
            p3 = fc.forecast_points[-1]

            answer = (
                f"Based on your 6-month historical weighted moving average, your projected cumulative balance "
                f"in 3 months is **{format_currency_inr(p3.projected_cumulative_balance)}** "
                f"(expected average monthly savings of **{format_currency_inr(fc.average_projected_monthly_savings)}**)."
            )

            metrics = [
                CopilotMetricCard(title="3-Month Projected Balance", value=format_currency_inr(p3.projected_cumulative_balance), subtitle="WMA Baseline"),
                CopilotMetricCard(title="Avg Monthly Projected Savings", value=format_currency_inr(fc.average_projected_monthly_savings), subtitle="Expected surplus"),
            ]

            table_data = [{"Month": p.month_label, "Projected Income": format_currency_inr(p.projected_income), "Projected Expenses": format_currency_inr(p.projected_expenses), "Projected Balance": format_currency_inr(p.projected_cumulative_balance)} for p in fc.forecast_points]

            return CopilotQueryResponse(
                query=raw_query,
                intent="CASH_FLOW_FORECAST",
                answer=answer,
                direct_metrics=metrics,
                data_table=table_data,
                suggested_followups=[
                    "What is my current financial health score?",
                    "How much do I need to save monthly for my goal?",
                    "How much did I spend this month?"
                ]
            )

        # 10. GENERAL / FALLBACK INTENT
        else:
            inc = overview.monthly_income.current_value
            exp = overview.monthly_expenses.current_value
            bal = overview.current_balance.current_value

            answer = (
                f"I am your **FinSight Financial Copilot**. Your current account balance is **{format_currency_inr(bal)}**, "
                f"with monthly income of **{format_currency_inr(inc)}** and expenses of **{format_currency_inr(exp)}**. "
                f"Ask me any question below to inspect your finances in detail."
            )

            metrics = [
                CopilotMetricCard(title="Current Balance", value=format_currency_inr(bal), subtitle="Liquid net worth"),
                CopilotMetricCard(title="Monthly Income", value=format_currency_inr(inc), subtitle="This cycle"),
                CopilotMetricCard(title="Monthly Expenses", value=format_currency_inr(exp), subtitle="This cycle")
            ]

            return CopilotQueryResponse(
                query=raw_query,
                intent="GENERAL_OVERVIEW",
                answer=answer,
                direct_metrics=metrics,
                data_table=None,
                suggested_followups=[
                    "How much did I spend this month?",
                    "What are my biggest expenses?",
                    "Which subscriptions cost me the most?",
                    "What is my current financial health score?",
                    "How much am I saving?",
                    "What anomalies or alerts do I have?"
                ],
                confidence=0.85
            )
