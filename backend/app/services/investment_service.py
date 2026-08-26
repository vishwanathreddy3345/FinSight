from datetime import datetime
from typing import List, Dict, Optional
from sqlalchemy.orm import Session
from sqlalchemy import desc, asc
from backend.app.models.investment import Investment, InvestmentPrice
from backend.app.schemas.investment import (
    InvestmentCreate, InvestmentUpdate, InvestmentOut,
    AssetAllocationPoint, PortfolioSummary
)
from backend.app.utils.exceptions import EntityNotFoundException, ForbiddenException

class InvestmentService:
    @staticmethod
    def _enrich_investment(inv: Investment) -> InvestmentOut:
        qty = float(inv.quantity)
        buy_p = float(inv.average_buy_price)
        cur_p = float(inv.current_price)

        invested_val = round(qty * buy_p, 2)
        current_val = round(qty * cur_p, 2)
        pl = round(current_val - invested_val, 2)
        ret_pct = round((pl / invested_val * 100.0), 2) if invested_val > 0 else 0.0

        return InvestmentOut(
            id=inv.id,
            user_id=inv.user_id,
            asset_name=inv.asset_name,
            symbol=inv.symbol,
            asset_type=inv.asset_type,
            quantity=qty,
            average_buy_price=buy_p,
            current_price=cur_p,
            invested_value=invested_val,
            current_value=current_val,
            profit_loss=pl,
            return_percentage=ret_pct,
            created_at=inv.created_at,
            updated_at=inv.updated_at
        )

    @staticmethod
    def create_investment(db: Session, user_id: int, inv_in: InvestmentCreate) -> InvestmentOut:
        # Check if benchmark price exists for symbol if current price is not updated
        current_p = inv_in.current_price
        bench = db.query(InvestmentPrice).filter(InvestmentPrice.symbol == inv_in.symbol.upper().strip()).first()
        if bench and (not current_p or current_p <= 0):
            current_p = bench.benchmark_price

        inv = Investment(
            user_id=user_id,
            asset_name=inv_in.asset_name.strip(),
            symbol=inv_in.symbol.upper().strip(),
            asset_type=inv_in.asset_type.upper(),
            quantity=round(float(inv_in.quantity), 4),
            average_buy_price=round(float(inv_in.average_buy_price), 2),
            current_price=round(float(current_p), 2)
        )
        db.add(inv)
        db.commit()
        db.refresh(inv)
        return InvestmentService._enrich_investment(inv)

    @staticmethod
    def get_investment(db: Session, user_id: int, inv_id: int) -> Investment:
        inv = db.query(Investment).filter(Investment.id == inv_id).first()
        if not inv:
            raise EntityNotFoundException("Investment", inv_id)
        if inv.user_id != user_id:
            raise ForbiddenException("You do not have permission to access this investment.")
        return inv

    @staticmethod
    def update_investment(db: Session, user_id: int, inv_id: int, inv_in: InvestmentUpdate) -> InvestmentOut:
        inv = InvestmentService.get_investment(db, user_id, inv_id)
        
        update_data = inv_in.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            if value is not None:
                if field == "quantity":
                    setattr(inv, field, round(float(value), 4))
                elif field in ["average_buy_price", "current_price"]:
                    setattr(inv, field, round(float(value), 2))
                elif field in ["symbol", "asset_type"]:
                    setattr(inv, field, str(value).upper().strip())
                elif isinstance(value, str):
                    setattr(inv, field, value.strip())
                else:
                    setattr(inv, field, value)

        db.commit()
        db.refresh(inv)
        return InvestmentService._enrich_investment(inv)

    @staticmethod
    def delete_investment(db: Session, user_id: int, inv_id: int) -> None:
        inv = InvestmentService.get_investment(db, user_id, inv_id)
        db.delete(inv)
        db.commit()

    @staticmethod
    def get_portfolio_summary(db: Session, user_id: int) -> PortfolioSummary:
        raw_holdings = db.query(Investment).filter(Investment.user_id == user_id).order_by(desc(Investment.quantity * Investment.current_price)).all()
        enriched = [InvestmentService._enrich_investment(h) for h in raw_holdings]

        total_invested = sum(h.invested_value for h in enriched)
        total_current = sum(h.current_value for h in enriched)
        total_pl = round(total_current - total_invested, 2)
        total_ret_pct = round((total_pl / total_invested * 100.0), 2) if total_invested > 0 else 0.0

        # Allocation by asset type
        allocation_map: Dict[str, Dict[str, float]] = {}
        for h in enriched:
            t = h.asset_type
            if t not in allocation_map:
                allocation_map[t] = {"invested": 0.0, "current": 0.0}
            allocation_map[t]["invested"] += h.invested_value
            allocation_map[t]["current"] += h.current_value

        allocation_points = []
        for t, vals in allocation_map.items():
            pct = (vals["current"] / total_current * 100.0) if total_current > 0 else 0.0
            allocation_points.append(AssetAllocationPoint(
                asset_type=t,
                total_invested=round(vals["invested"], 2),
                total_current_value=round(vals["current"], 2),
                percentage=round(pct, 1)
            ))

        allocation_points.sort(key=lambda x: x.total_current_value, reverse=True)

        return PortfolioSummary(
            total_invested_value=round(total_invested, 2),
            total_current_value=round(total_current, 2),
            total_profit_loss=total_pl,
            total_return_percentage=total_ret_pct,
            holdings_count=len(enriched),
            asset_allocation=allocation_points,
            holdings=enriched
        )
