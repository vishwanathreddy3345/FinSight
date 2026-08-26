from datetime import datetime, date
from sqlalchemy import Column, Integer, String, Float, Date, DateTime, ForeignKey, Index
from sqlalchemy.orm import relationship
from backend.app.database import Base

class Subscription(Base):
    __tablename__ = "subscriptions"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    merchant = Column(String(255), nullable=False, index=True)
    amount = Column(Float, nullable=False)
    billing_cycle = Column(String(50), default="MONTHLY", nullable=False)  # MONTHLY, YEARLY, WEEKLY
    next_billing_date = Column(Date, nullable=False)
    category = Column(String(100), default="Entertainment", nullable=False)
    status = Column(String(50), default="ACTIVE", nullable=False)  # ACTIVE, PAUSED, CANCELLED
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    user = relationship("User", back_populates="subscriptions")

    __table_args__ = (
        Index("idx_sub_user_status", "user_id", "status"),
        Index("idx_sub_user_merchant", "user_id", "merchant"),
    )
