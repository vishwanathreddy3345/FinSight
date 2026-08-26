import math
from datetime import date, datetime, timedelta
from typing import List, Dict, Optional
from sqlalchemy.orm import Session
from sqlalchemy import desc, func
from backend.app.models.transaction import Transaction
from backend.app.models.anomaly import Anomaly
from backend.app.schemas.anomaly import AnomalyOut, AnomalySummary
from backend.app.schemas.transaction import TransactionOut
from backend.app.utils.formatters import format_currency_inr

class AnomalyService:
    @staticmethod
    def detect_and_sync_anomalies(db: Session, user_id: int) -> List[Anomaly]:
        """Deterministic category Z-score and frequency outlier detection."""
        # 1. Fetch user expense transactions
        txns = db.query(Transaction).filter(
            Transaction.user_id == user_id,
            Transaction.type == "EXPENSE"
        ).order_by(desc(Transaction.date)).all()

        if not txns:
            return []

        # 2. Group transactions by category to calculate mean and std_dev
        cat_map: Dict[str, List[Transaction]] = {}
        for t in txns:
            cat_map.setdefault(t.category, []).append(t)

        detected_anomalies = []
        existing_anomaly_txn_ids = {
            a.transaction_id for a in db.query(Anomaly.transaction_id).filter(
                Anomaly.user_id == user_id,
                Anomaly.transaction_id.isnot(None)
            ).all()
        }

        for cat, cat_txns in cat_map.items():
            if len(cat_txns) < 5:
                continue

            amounts = [t.amount for t in cat_txns]
            mean = sum(amounts) / len(amounts)
            variance = sum((x - mean) ** 2 for x in amounts) / len(amounts)
            std_dev = math.sqrt(variance)

            # Skip categories with negligible variance
            if std_dev < 100.0:
                continue

            threshold_medium = mean + 2.0 * std_dev
            threshold_high = mean + 3.0 * std_dev

            # Check recent transactions (e.g. within last 90 days)
            cutoff_date = (max(t.date for t in cat_txns)) - timedelta(days=90)

            for t in cat_txns:
                if t.date < cutoff_date:
                    continue

                if t.amount >= threshold_medium and t.amount >= 2000.0:
                    if t.id not in existing_anomaly_txn_ids:
                        severity = "HIGH" if t.amount >= threshold_high or t.amount >= (3.5 * mean) else "MEDIUM"
                        conf = 0.95 if severity == "HIGH" else 0.85
                        formatted_amt = format_currency_inr(t.amount)
                        formatted_mean = format_currency_inr(mean)

                        reason = (
                            f"{formatted_amt} {t.category} transaction at '{t.merchant}' is significantly above "
                            f"your category benchmark (average: {formatted_mean}, +{(t.amount - mean)/std_dev:.1f}σ)."
                        )

                        anomaly = Anomaly(
                            user_id=user_id,
                            transaction_id=t.id,
                            reason=reason,
                            severity=severity,
                            confidence_score=conf
                        )
                        db.add(anomaly)
                        detected_anomalies.append(anomaly)
                        existing_anomaly_txn_ids.add(t.id)

        if detected_anomalies:
            db.commit()

        # Return full anomaly list
        return db.query(Anomaly).filter(Anomaly.user_id == user_id).order_by(desc(Anomaly.created_at)).all()

    @staticmethod
    def get_anomaly_summary(db: Session, user_id: int) -> AnomalySummary:
        anomalies = AnomalyService.detect_and_sync_anomalies(db, user_id)

        high_count = sum(1 for a in anomalies if a.severity == "HIGH")
        med_count = sum(1 for a in anomalies if a.severity == "MEDIUM")
        low_count = sum(1 for a in anomalies if a.severity == "LOW")

        items = []
        for a in anomalies:
            t_out = TransactionOut.model_validate(a.transaction) if a.transaction else None
            items.append(AnomalyOut(
                id=a.id,
                user_id=a.user_id,
                transaction_id=a.transaction_id,
                reason=a.reason,
                severity=a.severity,
                confidence_score=a.confidence_score,
                created_at=a.created_at,
                transaction=t_out
            ))

        return AnomalySummary(
            total_anomalies=len(anomalies),
            high_severity_count=high_count,
            medium_severity_count=med_count,
            low_severity_count=low_count,
            items=items
        )
