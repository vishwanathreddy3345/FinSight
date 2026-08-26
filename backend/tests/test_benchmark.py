import os
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from backend.app.models.user import User
from backend.app.models.transaction import Transaction
from backend.app.models.subscription import Subscription
from backend.app.models.goal import FinancialGoal
from backend.app.models.investment import Investment
from backend.app.services.auth_service import verify_password

def test_benchmark_database_volume_and_demo_user():
    db_path = "./finsight.db"
    assert os.path.exists(db_path), "Benchmark database finsight.db must exist."

    engine = create_engine(f"sqlite:///{db_path}")
    Session = sessionmaker(bind=engine)
    session = Session()

    try:
        # Check volume requirements from prompt:
        # Minimum 8,000+ transactions
        txn_count = session.query(Transaction).count()
        assert txn_count >= 8000, f"Expected at least 8,000 transactions, found {txn_count}"

        # Minimum 500+ subscriptions
        sub_count = session.query(Subscription).count()
        assert sub_count >= 500, f"Expected at least 500 subscriptions, found {sub_count}"

        # Minimum 1,000+ goals
        goal_count = session.query(FinancialGoal).count()
        assert goal_count >= 1000, f"Expected at least 1,000 financial goals, found {goal_count}"

        # Minimum 500+ investments
        inv_count = session.query(Investment).count()
        assert inv_count >= 500, f"Expected at least 500 investments, found {inv_count}"

        # Verify demo user existence & password hashing
        demo_user = session.query(User).filter(User.email == "demo@finsight.app").first()
        assert demo_user is not None, "Demo user demo@finsight.app must exist"
        assert verify_password("FinSight@2026", demo_user.hashed_password) is True

        # Check CSV files exist in data/
        data_dir = os.path.join(os.path.dirname(__file__), "..", "data")
        assert os.path.exists(os.path.join(data_dir, "transactions.csv"))
        assert os.path.exists(os.path.join(data_dir, "subscriptions.csv"))
        assert os.path.exists(os.path.join(data_dir, "goals.csv"))
        assert os.path.exists(os.path.join(data_dir, "investments.csv"))
        assert os.path.exists(os.path.join(data_dir, "users.csv"))

    finally:
        session.close()
