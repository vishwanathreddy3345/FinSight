from datetime import datetime, date
from sqlalchemy import Column, Integer, String, Float, Date, DateTime, ForeignKey, Index
from sqlalchemy.orm import relationship
from backend.app.database import Base

class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    date = Column(Date, nullable=False, index=True)
    description = Column(String(500), nullable=False)
    merchant = Column(String(255), nullable=False, index=True)
    amount = Column(Float, nullable=False)
    type = Column(String(50), nullable=False)  # INCOME or EXPENSE
    category = Column(String(100), nullable=False, index=True)
    payment_method = Column(String(100), default="Credit Card", nullable=False)  # UPI, Credit Card, Debit Card, Net Banking, Cash
    notes = Column(String(1000), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    user = relationship("User", back_populates="transactions")
    anomalies = relationship("Anomaly", back_populates="transaction", cascade="all, delete-orphan")

    __table_args__ = (
        Index("idx_user_date", "user_id", "date"),
        Index("idx_user_category", "user_id", "category"),
        Index("idx_user_type", "user_id", "type"),
        Index("idx_user_merchant", "user_id", "merchant"),
    )
