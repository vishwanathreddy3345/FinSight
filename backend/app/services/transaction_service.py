import re
from datetime import date, datetime
from typing import Optional, List, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import func, or_, desc, asc
from backend.app.models.transaction import Transaction
from backend.app.models.category import CategoryRule
from backend.app.schemas.transaction import TransactionCreate, TransactionUpdate, CategorySuggestionResponse
from backend.app.schemas.common import PaginatedResponse
from backend.app.utils.exceptions import EntityNotFoundException, ForbiddenException

# Default deterministic category mapping rules
DEFAULT_CATEGORY_RULES = {
    "food": ["swiggy", "zomato", "starbucks", "mcdonald", "dominos", "kfc", "burger king", "subway", "cafe", "restaurant", "dining", "diner", "supermarket", "groceries", "blinkit", "zepto", "instamart", "bigbasket", "dmart"],
    "transport": ["uber", "ola", "rapido", "metro", "shell", "petrol", "fuel", "gas station", "railway", "irctc", "flight", "indigo", "air india", "parking", "toll"],
    "entertainment": ["netflix", "spotify", "prime video", "disney", "hotstar", "youtube", "cinema", "pvr", "inox", "bookmyshow", "apple music", "steam", "playstation", "xbox"],
    "shopping": ["amazon", "flipkart", "myntra", "zara", "h&m", "nike", "adidas", "uniqlo", "apple store", "electronics", "retail", "croma", "reliance digital"],
    "utilities": ["electricity", "bescom", "tneb", "water board", "airtel", "jio", "vodafone", "broadband", "wifi", "piped gas", "utility", "cylinder", "lpg", "maintenance"],
    "healthcare": ["pharmacy", "apollo", "medplus", "hospital", "clinic", "dental", "diagnostic", "1mg", "practo", "doctor", "medicine", "lab"],
    "education": ["coursera", "udemy", "tuition", "school", "university", "college", "books", "kindle", "edx", "course", "training"],
    "housing": ["rent", "landlord", "mortgage", "housing society", "home loan", "property tax"],
    "income": ["salary", "payroll", "dividend", "interest", "freelance", "consulting", "bonus", "client payment", "upwork", "stripe payout", "cashback"]
}

class TransactionService:
    @staticmethod
    def suggest_category(db: Session, merchant: str, description: Optional[str] = None) -> CategorySuggestionResponse:
        text = f"{merchant} {description or ''}".lower()

        # 1. Check custom user/database rules
        db_rules = db.query(CategoryRule).all()
        for rule in db_rules:
            if re.search(r'\b' + re.escape(rule.keyword.lower()) + r'\b', text):
                return CategorySuggestionResponse(
                    category=rule.category_name.capitalize(),
                    confidence=rule.confidence,
                    rule_matched=rule.keyword
                )

        # 2. Check default deterministic rule table
        for category, keywords in DEFAULT_CATEGORY_RULES.items():
            for kw in keywords:
                if kw in text:
                    return CategorySuggestionResponse(
                        category=category.capitalize(),
                        confidence=95,
                        rule_matched=kw
                    )

        return CategorySuggestionResponse(
            category="Other",
            confidence=50,
            rule_matched=None
        )

    @staticmethod
    def create_transaction(db: Session, user_id: int, txn_in: TransactionCreate) -> Transaction:
        # If category is not provided or empty, attempt auto-suggestion
        category = txn_in.category
        if not category or category.lower() == "auto":
            suggestion = TransactionService.suggest_category(db, txn_in.merchant, txn_in.description)
            category = suggestion.category

        txn = Transaction(
            user_id=user_id,
            date=txn_in.date,
            description=txn_in.description.strip(),
            merchant=txn_in.merchant.strip(),
            amount=round(float(txn_in.amount), 2),
            type=txn_in.type.upper(),
            category=category.strip(),
            payment_method=txn_in.payment_method.strip(),
            notes=txn_in.notes.strip() if txn_in.notes else None
        )
        db.add(txn)
        db.commit()
        db.refresh(txn)
        return txn

    @staticmethod
    def get_transaction(db: Session, user_id: int, txn_id: int) -> Transaction:
        txn = db.query(Transaction).filter(Transaction.id == txn_id).first()
        if not txn:
            raise EntityNotFoundException("Transaction", txn_id)
        if txn.user_id != user_id:
            raise ForbiddenException("You do not have permission to access this transaction.")
        return txn

    @staticmethod
    def update_transaction(db: Session, user_id: int, txn_id: int, txn_in: TransactionUpdate) -> Transaction:
        txn = TransactionService.get_transaction(db, user_id, txn_id)
        
        update_data = txn_in.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            if value is not None:
                if field == "amount":
                    setattr(txn, field, round(float(value), 2))
                elif field == "type":
                    setattr(txn, field, str(value).upper())
                elif isinstance(value, str):
                    setattr(txn, field, value.strip())
                else:
                    setattr(txn, field, value)

        db.commit()
        db.refresh(txn)
        return txn

    @staticmethod
    def delete_transaction(db: Session, user_id: int, txn_id: int) -> None:
        txn = TransactionService.get_transaction(db, user_id, txn_id)
        db.delete(txn)
        db.commit()

    @staticmethod
    def list_transactions(
        db: Session,
        user_id: int,
        page: int = 1,
        page_size: int = 20,
        search: Optional[str] = None,
        category: Optional[str] = None,
        type: Optional[str] = None,
        payment_method: Optional[str] = None,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        min_amount: Optional[float] = None,
        max_amount: Optional[float] = None,
        sort_by: str = "date",
        sort_order: str = "desc"
    ) -> Tuple[List[Transaction], int]:
        query = db.query(Transaction).filter(Transaction.user_id == user_id)

        if search:
            s = f"%{search.strip()}%"
            query = query.filter(
                or_(
                    Transaction.description.ilike(s),
                    Transaction.merchant.ilike(s),
                    Transaction.category.ilike(s),
                    Transaction.notes.ilike(s)
                )
            )

        if category and category.lower() != "all":
            query = query.filter(Transaction.category.ilike(category.strip()))

        if type and type.upper() in ["INCOME", "EXPENSE"]:
            query = query.filter(Transaction.type == type.upper())

        if payment_method and payment_method.lower() != "all":
            query = query.filter(Transaction.payment_method == payment_method.strip())

        if start_date:
            query = query.filter(Transaction.date >= start_date)

        if end_date:
            query = query.filter(Transaction.date <= end_date)

        if min_amount is not None:
            query = query.filter(Transaction.amount >= min_amount)

        if max_amount is not None:
            query = query.filter(Transaction.amount <= max_amount)

        total = query.count()

        # Sorting
        sort_column = getattr(Transaction, sort_by, Transaction.date)
        if sort_order.lower() == "asc":
            query = query.order_by(asc(sort_column), asc(Transaction.id))
        else:
            query = query.order_by(desc(sort_column), desc(Transaction.id))

        offset = (page - 1) * page_size
        items = query.offset(offset).limit(page_size).all()

        return items, total
