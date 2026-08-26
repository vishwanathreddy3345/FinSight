import re
from datetime import date, datetime, timedelta
from typing import List, Dict, Optional
from sqlalchemy.orm import Session
from sqlalchemy import desc, asc
from backend.app.models.subscription import Subscription
from backend.app.schemas.subscription import (
    SubscriptionCreate, SubscriptionUpdate, SubscriptionSummary,
    SubscriptionOut, DuplicateAlert
)
from backend.app.utils.exceptions import EntityNotFoundException, ForbiddenException

class SubscriptionService:
    @staticmethod
    def create_subscription(db: Session, user_id: int, sub_in: SubscriptionCreate) -> Subscription:
        sub = Subscription(
            user_id=user_id,
            merchant=sub_in.merchant.strip(),
            amount=round(float(sub_in.amount), 2),
            billing_cycle=sub_in.billing_cycle.upper(),
            next_billing_date=sub_in.next_billing_date,
            category=sub_in.category.strip(),
            status=sub_in.status.upper()
        )
        db.add(sub)
        db.commit()
        db.refresh(sub)
        return sub

    @staticmethod
    def get_subscription(db: Session, user_id: int, sub_id: int) -> Subscription:
        sub = db.query(Subscription).filter(Subscription.id == sub_id).first()
        if not sub:
            raise EntityNotFoundException("Subscription", sub_id)
        if sub.user_id != user_id:
            raise ForbiddenException("You do not have permission to access this subscription.")
        return sub

    @staticmethod
    def update_subscription(db: Session, user_id: int, sub_id: int, sub_in: SubscriptionUpdate) -> Subscription:
        sub = SubscriptionService.get_subscription(db, user_id, sub_id)
        
        update_data = sub_in.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            if value is not None:
                if field == "amount":
                    setattr(sub, field, round(float(value), 2))
                elif field in ["billing_cycle", "status"]:
                    setattr(sub, field, str(value).upper())
                elif isinstance(value, str):
                    setattr(sub, field, value.strip())
                else:
                    setattr(sub, field, value)

        db.commit()
        db.refresh(sub)
        return sub

    @staticmethod
    def delete_subscription(db: Session, user_id: int, sub_id: int) -> None:
        sub = SubscriptionService.get_subscription(db, user_id, sub_id)
        db.delete(sub)
        db.commit()

    @staticmethod
    def list_subscriptions(db: Session, user_id: int, status: Optional[str] = None) -> List[Subscription]:
        query = db.query(Subscription).filter(Subscription.user_id == user_id)
        if status and status.upper() != "ALL":
            query = query.filter(Subscription.status == status.upper())
        return query.order_by(asc(Subscription.next_billing_date)).all()

    @staticmethod
    def find_potential_duplicates(subs: List[Subscription]) -> List[DuplicateAlert]:
        """Detect possible duplicate subscriptions when merchant is identical/similar."""
        alerts: List[DuplicateAlert] = []
        active_subs = [s for s in subs if s.status == "ACTIVE"]

        # Group by normalized merchant name
        def normalize_merchant(name: str) -> str:
            cleaned = re.sub(r'[^a-zA-Z0-9]', '', name.lower())
            for prefix in ["monthly", "annual", "subscription", "premium", "standard", "basic", "pro", "plan"]:
                cleaned = cleaned.replace(prefix, "")
            return cleaned

        merchant_groups: Dict[str, List[Subscription]] = {}
        for s in active_subs:
            norm = normalize_merchant(s.merchant)
            if not norm:
                norm = s.merchant.lower()
            merchant_groups.setdefault(norm, []).append(s)

        for norm_name, group in merchant_groups.items():
            if len(group) > 1:
                sub_ids = [s.id for s in group]
                amounts = [s.amount for s in group]
                names = ", ".join([f"'{s.merchant}' (₹{s.amount:.2f})" for s in group])
                alerts.append(DuplicateAlert(
                    merchant=group[0].merchant,
                    subscription_ids=sub_ids,
                    amounts=amounts,
                    message=f"Potential duplicate subscription detected across {len(group)} active services: {names}. Review to avoid double billing."
                ))

        return alerts

    @staticmethod
    def get_subscription_summary(db: Session, user_id: int) -> SubscriptionSummary:
        subs = SubscriptionService.list_subscriptions(db, user_id)

        active_subs = [s for s in subs if s.status == "ACTIVE"]
        paused_subs = [s for s in subs if s.status == "PAUSED"]

        monthly_total = 0.0
        yearly_total = 0.0

        for s in active_subs:
            if s.billing_cycle == "MONTHLY":
                monthly_total += s.amount
                yearly_total += s.amount * 12.0
            elif s.billing_cycle == "YEARLY":
                monthly_total += s.amount / 12.0
                yearly_total += s.amount
            elif s.billing_cycle == "WEEKLY":
                monthly_total += (s.amount * 52.0) / 12.0
                yearly_total += s.amount * 52.0

        # Upcoming in next 30 days
        now_d = date.today()
        upcoming = sorted(
            [s for s in active_subs if s.next_billing_date >= now_d],
            key=lambda x: x.next_billing_date
        )[:6]

        duplicates = SubscriptionService.find_potential_duplicates(subs)

        return SubscriptionSummary(
            total_monthly_cost=round(monthly_total, 2),
            total_yearly_cost=round(yearly_total, 2),
            active_count=len(active_subs),
            paused_count=len(paused_subs),
            upcoming_payments=[SubscriptionOut.model_validate(s) for s in upcoming],
            potential_duplicates=duplicates
        )
