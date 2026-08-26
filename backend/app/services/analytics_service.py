from datetime import date, datetime, timedelta
from typing import List, Dict, Optional, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, desc, asc
from dateutil.relativedelta import relativedelta
from backend.app.models.transaction import Transaction
from backend.app.models.subscription import Subscription
from backend.app.schemas.analytics import (
    KPICard, DashboardOverview, CashFlowDataPoint,
    CategorySpendingPoint, MerchantSpendingPoint, CategoryGrowthPoint,
    AnalyticsFullResponse
)

class AnalyticsService:
    @staticmethod
    def get_latest_transaction_date(db: Session, user_id: int) -> date:
        latest = db.query(func.max(Transaction.date)).filter(Transaction.user_id == user_id).scalar()
        return latest if latest else date.today()

    @staticmethod
    def get_kpi_overview(db: Session, user_id: int, ref_date: Optional[date] = None) -> DashboardOverview:
        if not ref_date:
            ref_date = AnalyticsService.get_latest_transaction_date(db, user_id)

        # Current Month Range
        cur_start = date(ref_date.year, ref_date.month, 1)
        if ref_date.month == 12:
            cur_end = date(ref_date.year + 1, 1, 1) - timedelta(days=1)
        else:
            cur_end = date(ref_date.year, ref_date.month + 1, 1) - timedelta(days=1)

        # Previous Month Range
        prev_month_date = cur_start - timedelta(days=1)
        prev_start = date(prev_month_date.year, prev_month_date.month, 1)
        prev_end = cur_start - timedelta(days=1)

        # Current Month Metrics
        cur_income = db.query(func.coalesce(func.sum(Transaction.amount), 0.0)).filter(
            Transaction.user_id == user_id,
            Transaction.type == "INCOME",
            Transaction.date >= cur_start,
            Transaction.date <= cur_end
        ).scalar()

        cur_expenses = db.query(func.coalesce(func.sum(Transaction.amount), 0.0)).filter(
            Transaction.user_id == user_id,
            Transaction.type == "EXPENSE",
            Transaction.date >= cur_start,
            Transaction.date <= cur_end
        ).scalar()

        # Previous Month Metrics
        prev_income = db.query(func.coalesce(func.sum(Transaction.amount), 0.0)).filter(
            Transaction.user_id == user_id,
            Transaction.type == "INCOME",
            Transaction.date >= prev_start,
            Transaction.date <= prev_end
        ).scalar()

        prev_expenses = db.query(func.coalesce(func.sum(Transaction.amount), 0.0)).filter(
            Transaction.user_id == user_id,
            Transaction.type == "EXPENSE",
            Transaction.date >= prev_start,
            Transaction.date <= prev_end
        ).scalar()

        # All-time Net Balance
        all_time_income = db.query(func.coalesce(func.sum(Transaction.amount), 0.0)).filter(
            Transaction.user_id == user_id,
            Transaction.type == "INCOME",
            Transaction.date <= cur_end
        ).scalar()

        all_time_expenses = db.query(func.coalesce(func.sum(Transaction.amount), 0.0)).filter(
            Transaction.user_id == user_id,
            Transaction.type == "EXPENSE",
            Transaction.date <= cur_end
        ).scalar()
        current_balance = all_time_income - all_time_expenses

        prev_all_time_income = db.query(func.coalesce(func.sum(Transaction.amount), 0.0)).filter(
            Transaction.user_id == user_id,
            Transaction.type == "INCOME",
            Transaction.date <= prev_end
        ).scalar()
        prev_all_time_expenses = db.query(func.coalesce(func.sum(Transaction.amount), 0.0)).filter(
            Transaction.user_id == user_id,
            Transaction.type == "EXPENSE",
            Transaction.date <= prev_end
        ).scalar()
        prev_balance = prev_all_time_income - prev_all_time_expenses

        # Calculate Trends and Changes
        def calc_change(cur: float, prev: float):
            if prev == 0:
                return (100.0 if cur > 0 else 0.0, "UP" if cur > 0 else "FLAT")
            pct = ((cur - prev) / abs(prev)) * 100.0
            trend = "UP" if pct > 0.5 else ("DOWN" if pct < -0.5 else "FLAT")
            return round(pct, 1), trend

        balance_change, balance_trend = calc_change(current_balance, prev_balance)
        income_change, income_trend = calc_change(cur_income, prev_income)
        expense_change, expense_trend = calc_change(cur_expenses, prev_expenses)

        cur_savings_rate = ((cur_income - cur_expenses) / cur_income * 100.0) if cur_income > 0 else 0.0
        prev_savings_rate = ((prev_income - prev_expenses) / prev_income * 100.0) if prev_income > 0 else 0.0
        savings_change = round(cur_savings_rate - prev_savings_rate, 1)
        savings_trend = "UP" if savings_change > 0.5 else ("DOWN" if savings_change < -0.5 else "FLAT")

        return DashboardOverview(
            current_balance=KPICard(
                label="Current Balance",
                current_value=round(current_balance, 2),
                previous_value=round(prev_balance, 2),
                change_percentage=abs(balance_change),
                trend=balance_trend,
                is_positive=(balance_change >= 0)
            ),
            monthly_income=KPICard(
                label="Monthly Income",
                current_value=round(cur_income, 2),
                previous_value=round(prev_income, 2),
                change_percentage=abs(income_change),
                trend=income_trend,
                is_positive=(income_change >= 0)
            ),
            monthly_expenses=KPICard(
                label="Monthly Expenses",
                current_value=round(cur_expenses, 2),
                previous_value=round(prev_expenses, 2),
                change_percentage=abs(expense_change),
                trend=expense_trend,
                is_positive=(expense_change <= 0)  # Lower expenses is positive
            ),
            savings_rate=KPICard(
                label="Savings Rate",
                current_value=round(cur_savings_rate, 1),
                previous_value=round(prev_savings_rate, 1),
                change_percentage=abs(savings_change),
                trend=savings_trend,
                is_positive=(savings_change >= 0)
            )
        )

    @staticmethod
    def get_cash_flow(db: Session, user_id: int, period: str = "6m", ref_date: Optional[date] = None) -> List[CashFlowDataPoint]:
        if not ref_date:
            ref_date = AnalyticsService.get_latest_transaction_date(db, user_id)

        points: List[CashFlowDataPoint] = []

        if period == "7d":
            start_d = ref_date - timedelta(days=6)
            cur = start_d
            while cur <= ref_date:
                inc = db.query(func.coalesce(func.sum(Transaction.amount), 0.0)).filter(
                    Transaction.user_id == user_id,
                    Transaction.type == "INCOME",
                    Transaction.date == cur
                ).scalar()
                exp = db.query(func.coalesce(func.sum(Transaction.amount), 0.0)).filter(
                    Transaction.user_id == user_id,
                    Transaction.type == "EXPENSE",
                    Transaction.date == cur
                ).scalar()
                points.append(CashFlowDataPoint(
                    date=cur.isoformat(),
                    label=cur.strftime("%b %d"),
                    income=round(inc, 2),
                    expenses=round(exp, 2),
                    net_savings=round(inc - exp, 2)
                ))
                cur += timedelta(days=1)

        elif period == "30d":
            start_d = ref_date - timedelta(days=29)
            cur = start_d
            while cur <= ref_date:
                inc = db.query(func.coalesce(func.sum(Transaction.amount), 0.0)).filter(
                    Transaction.user_id == user_id,
                    Transaction.type == "INCOME",
                    Transaction.date == cur
                ).scalar()
                exp = db.query(func.coalesce(func.sum(Transaction.amount), 0.0)).filter(
                    Transaction.user_id == user_id,
                    Transaction.type == "EXPENSE",
                    Transaction.date == cur
                ).scalar()
                points.append(CashFlowDataPoint(
                    date=cur.isoformat(),
                    label=cur.strftime("%d %b"),
                    income=round(inc, 2),
                    expenses=round(exp, 2),
                    net_savings=round(inc - exp, 2)
                ))
                cur += timedelta(days=1)

        else:
            # Monthly aggregations: "3m", "6m", "12m"
            num_months = 3 if period == "3m" else (12 if period == "12m" else 6)
            start_month_date = date(ref_date.year, ref_date.month, 1) - relativedelta(months=num_months - 1)

            cur_m = start_month_date
            for _ in range(num_months):
                m_start = cur_m
                if cur_m.month == 12:
                    m_end = date(cur_m.year + 1, 1, 1) - timedelta(days=1)
                else:
                    m_end = date(cur_m.year, cur_m.month + 1, 1) - timedelta(days=1)

                inc = db.query(func.coalesce(func.sum(Transaction.amount), 0.0)).filter(
                    Transaction.user_id == user_id,
                    Transaction.type == "INCOME",
                    Transaction.date >= m_start,
                    Transaction.date <= m_end
                ).scalar()

                exp = db.query(func.coalesce(func.sum(Transaction.amount), 0.0)).filter(
                    Transaction.user_id == user_id,
                    Transaction.type == "EXPENSE",
                    Transaction.date >= m_start,
                    Transaction.date <= m_end
                ).scalar()

                points.append(CashFlowDataPoint(
                    date=m_start.isoformat(),
                    label=m_start.strftime("%b %Y"),
                    income=round(inc, 2),
                    expenses=round(exp, 2),
                    net_savings=round(inc - exp, 2)
                ))
                cur_m = cur_m + relativedelta(months=1)

        return points

    @staticmethod
    def get_category_spending(db: Session, user_id: int, period: str = "monthly", ref_date: Optional[date] = None) -> List[CategorySpendingPoint]:
        if not ref_date:
            ref_date = AnalyticsService.get_latest_transaction_date(db, user_id)

        if period == "quarterly":
            start_d = ref_date - relativedelta(months=3)
        elif period == "yearly":
            start_d = ref_date - relativedelta(months=12)
        else:
            # monthly
            start_d = date(ref_date.year, ref_date.month, 1)

        total_expense = db.query(func.coalesce(func.sum(Transaction.amount), 0.0)).filter(
            Transaction.user_id == user_id,
            Transaction.type == "EXPENSE",
            Transaction.date >= start_d,
            Transaction.date <= ref_date
        ).scalar()

        results = db.query(
            Transaction.category,
            func.sum(Transaction.amount).label("total"),
            func.count(Transaction.id).label("count")
        ).filter(
            Transaction.user_id == user_id,
            Transaction.type == "EXPENSE",
            Transaction.date >= start_d,
            Transaction.date <= ref_date
        ).group_by(Transaction.category).order_by(desc("total")).all()

        points = []
        for cat, amt, cnt in results:
            pct = (amt / total_expense * 100.0) if total_expense > 0 else 0.0
            points.append(CategorySpendingPoint(
                category=cat,
                amount=round(float(amt), 2),
                percentage=round(pct, 1),
                transaction_count=cnt
            ))
        return points

    @staticmethod
    def get_top_merchants(db: Session, user_id: int, limit: int = 10, ref_date: Optional[date] = None) -> List[MerchantSpendingPoint]:
        if not ref_date:
            ref_date = AnalyticsService.get_latest_transaction_date(db, user_id)

        start_d = ref_date - relativedelta(months=3)

        results = db.query(
            Transaction.merchant,
            Transaction.category,
            func.sum(Transaction.amount).label("total"),
            func.count(Transaction.id).label("count")
        ).filter(
            Transaction.user_id == user_id,
            Transaction.type == "EXPENSE",
            Transaction.date >= start_d,
            Transaction.date <= ref_date
        ).group_by(Transaction.merchant, Transaction.category).order_by(desc("total")).limit(limit).all()

        return [
            MerchantSpendingPoint(
                merchant=m,
                category=c,
                amount=round(float(amt), 2),
                transaction_count=cnt
            )
            for m, c, amt, cnt in results
        ]

    @staticmethod
    def get_category_growth(db: Session, user_id: int, ref_date: Optional[date] = None) -> List[CategoryGrowthPoint]:
        if not ref_date:
            ref_date = AnalyticsService.get_latest_transaction_date(db, user_id)

        # Current Month
        cur_start = date(ref_date.year, ref_date.month, 1)
        if ref_date.month == 12:
            cur_end = date(ref_date.year + 1, 1, 1) - timedelta(days=1)
        else:
            cur_end = date(ref_date.year, ref_date.month + 1, 1) - timedelta(days=1)

        # Previous Month
        prev_month_date = cur_start - timedelta(days=1)
        prev_start = date(prev_month_date.year, prev_month_date.month, 1)
        prev_end = cur_start - timedelta(days=1)

        cur_cats = dict(db.query(
            Transaction.category,
            func.sum(Transaction.amount)
        ).filter(
            Transaction.user_id == user_id,
            Transaction.type == "EXPENSE",
            Transaction.date >= cur_start,
            Transaction.date <= cur_end
        ).group_by(Transaction.category).all())

        prev_cats = dict(db.query(
            Transaction.category,
            func.sum(Transaction.amount)
        ).filter(
            Transaction.user_id == user_id,
            Transaction.type == "EXPENSE",
            Transaction.date >= prev_start,
            Transaction.date <= prev_end
        ).group_by(Transaction.category).all())

        all_keys = set(cur_cats.keys()).union(set(prev_cats.keys()))
        growth_points = []

        for cat in all_keys:
            c_val = float(cur_cats.get(cat, 0.0))
            p_val = float(prev_cats.get(cat, 0.0))
            if p_val == 0:
                growth = 100.0 if c_val > 0 else 0.0
            else:
                growth = ((c_val - p_val) / p_val) * 100.0

            growth_points.append(CategoryGrowthPoint(
                category=cat,
                current_period=round(c_val, 2),
                previous_period=round(p_val, 2),
                growth_rate=round(growth, 1)
            ))

        growth_points.sort(key=lambda x: x.current_period, reverse=True)
        return growth_points

    @staticmethod
    def get_full_analytics(db: Session, user_id: int, period: str = "monthly") -> AnalyticsFullResponse:
        ref_date = AnalyticsService.get_latest_transaction_date(db, user_id)
        overview = AnalyticsService.get_kpi_overview(db, user_id, ref_date)
        cash_flow = AnalyticsService.get_cash_flow(db, user_id, period="6m", ref_date=ref_date)
        categories = AnalyticsService.get_category_spending(db, user_id, period=period, ref_date=ref_date)
        merchants = AnalyticsService.get_top_merchants(db, user_id, limit=8, ref_date=ref_date)
        growth = AnalyticsService.get_category_growth(db, user_id, ref_date=ref_date)

        # Average transaction size
        avg_txn = db.query(func.avg(Transaction.amount)).filter(
            Transaction.user_id == user_id,
            Transaction.type == "EXPENSE"
        ).scalar() or 0.0

        # Recurring subscription monthly vs discretionary
        recurring_sum = 0.0
        subs = db.query(Subscription).filter(Subscription.user_id == user_id, Subscription.status == "ACTIVE").all()
        for s in subs:
            if s.billing_cycle == "MONTHLY":
                recurring_sum += s.amount
            elif s.billing_cycle == "YEARLY":
                recurring_sum += s.amount / 12.0
            elif s.billing_cycle == "WEEKLY":
                recurring_sum += s.amount * 4.33

        monthly_exp = overview.monthly_expenses.current_value
        discretionary = max(0.0, monthly_exp - recurring_sum)

        return AnalyticsFullResponse(
            period=period,
            overview=overview,
            cash_flow=cash_flow,
            categories=categories,
            top_merchants=merchants,
            category_growth=growth,
            average_transaction_size=round(float(avg_txn), 2),
            recurring_vs_discretionary={
                "recurring": round(recurring_sum, 2),
                "discretionary": round(discretionary, 2)
            }
        )
