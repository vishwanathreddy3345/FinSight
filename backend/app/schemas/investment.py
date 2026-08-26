from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime
from typing import Optional, List, Dict

class InvestmentBase(BaseModel):
    asset_name: str = Field(..., min_length=1, max_length=255)
    symbol: str = Field(..., min_length=1, max_length=50)
    asset_type: str = Field(..., pattern="^(STOCK|ETF|MUTUAL_FUND|CRYPTO|OTHER)$")
    quantity: float = Field(..., gt=0)
    average_buy_price: float = Field(..., gt=0)
    current_price: float = Field(..., gt=0)

class InvestmentCreate(InvestmentBase):
    pass

class InvestmentUpdate(BaseModel):
    asset_name: Optional[str] = None
    symbol: Optional[str] = None
    asset_type: Optional[str] = Field(default=None, pattern="^(STOCK|ETF|MUTUAL_FUND|CRYPTO|OTHER)$")
    quantity: Optional[float] = Field(default=None, gt=0)
    average_buy_price: Optional[float] = Field(default=None, gt=0)
    current_price: Optional[float] = Field(default=None, gt=0)

class InvestmentOut(InvestmentBase):
    id: int
    user_id: int
    invested_value: float
    current_value: float
    profit_loss: float
    return_percentage: float
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

class AssetAllocationPoint(BaseModel):
    asset_type: str
    total_invested: float
    total_current_value: float
    percentage: float

class PortfolioSummary(BaseModel):
    total_invested_value: float
    total_current_value: float
    total_profit_loss: float
    total_return_percentage: float
    holdings_count: int
    asset_allocation: List[AssetAllocationPoint]
    holdings: List[InvestmentOut]
    disclaimer: str = "Benchmark market prices are simulated demo quotes for analytical modeling."
