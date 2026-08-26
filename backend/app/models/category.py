from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime
from backend.app.database import Base

class Category(Base):
    __tablename__ = "categories"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(100), unique=True, index=True, nullable=False)
    icon = Column(String(50), nullable=True)
    color = Column(String(50), nullable=True)
    type = Column(String(50), default="EXPENSE", nullable=False)  # INCOME / EXPENSE
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

class CategoryRule(Base):
    __tablename__ = "category_rules"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    keyword = Column(String(100), unique=True, index=True, nullable=False)
    category_name = Column(String(100), nullable=False)
    confidence = Column(Integer, default=100)  # percentage
