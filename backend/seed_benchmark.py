import os
import sys
import csv
import random
import math
from datetime import date, datetime, timedelta
from dateutil.relativedelta import relativedelta

# Ensure root workspace is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from sqlalchemy.orm import Session

from backend.app.database import engine, SessionLocal, Base
from backend.app.models.user import User
from backend.app.models.category import Category, CategoryRule
from backend.app.models.transaction import Transaction
from backend.app.models.subscription import Subscription
from backend.app.models.goal import FinancialGoal
from backend.app.models.investment import Investment, InvestmentPrice
from backend.app.models.anomaly import Anomaly
from backend.app.models.insight import Insight
from backend.app.services.auth_service import hash_password
from backend.app.services.anomaly_service import AnomalyService
from backend.app.services.insights_service import InsightsService

# Ensure deterministic generation
random.seed(42)

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
os.makedirs(DATA_DIR, exist_ok=True)

BENCHMARK_USERS = [
    {
        "email": "demo@finsight.app",
        "name": "Alex Morgan (Demo User)",
        "password": "FinSight@2026",
        "role": "USER",
        "monthly_salary": 145000.0,
        "bonus_months": [3, 10],
        "profile": "balanced"
    },
    {
        "email": "saver@finsight.app",
        "name": "Aarav Patel (Excellent Saver)",
        "password": "FinSight@2026",
        "role": "USER",
        "monthly_salary": 180000.0,
        "bonus_months": [4, 11],
        "profile": "saver"
    },
    {
        "email": "spender@finsight.app",
        "name": "Rohan Sharma (Average Spender)",
        "password": "FinSight@2026",
        "role": "USER",
        "monthly_salary": 95000.0,
        "bonus_months": [3],
        "profile": "average"
    },
    {
        "email": "highspender@finsight.app",
        "name": "Vikram Mehra (High Spender)",
        "password": "FinSight@2026",
        "role": "USER",
        "monthly_salary": 250000.0,
        "bonus_months": [6, 12],
        "profile": "high_spender"
    },
    {
        "email": "subheavy@finsight.app",
        "name": "Ananya Iyer (Subscription Heavy)",
        "password": "FinSight@2026",
        "role": "USER",
        "monthly_salary": 120000.0,
        "bonus_months": [5],
        "profile": "sub_heavy"
    },
    {
        "email": "freelancer@finsight.app",
        "name": "Priya Nair (Irregular Income)",
        "password": "FinSight@2026",
        "role": "USER",
        "monthly_salary": 80000.0,
        "bonus_months": [],
        "profile": "freelancer"
    },
    {
        "email": "growth@finsight.app",
        "name": "Karan Verma (High Growth Tech)",
        "password": "FinSight@2026",
        "role": "USER",
        "monthly_salary": 210000.0,
        "bonus_months": [1, 7],
        "profile": "growth"
    },
    {
        "email": "investor@finsight.app",
        "name": "Siddharth Rao (Investment Focused)",
        "password": "FinSight@2026",
        "role": "USER",
        "monthly_salary": 160000.0,
        "bonus_months": [3, 9],
        "profile": "investor"
    }
]

# Additional synthetic shadow users to generate the full volume scale
EXTRA_USER_COUNT = 45  # 8 main + 45 extra = 53 users to hit 8000+ txns, 500+ subs, 1000+ goals, 500+ inv

MERCHANTS_BY_CATEGORY = {
    "Housing": [
        ("Landlord Rent Transfer", 25000, 45000),
        ("Society Maintenance Corp", 2500, 6000),
        ("Home Loan EMI - HDFC", 32000, 55000),
        ("Property Tax Portal", 4000, 12000)
    ],
    "Food": [
        ("Swiggy Gourmet", 350, 2200),
        ("Zomato Delivery", 280, 1800),
        ("Blinkit Groceries", 450, 3200),
        ("Instamart Quick Mart", 300, 2500),
        ("Starbucks Coffee", 320, 950),
        ("Nature's Basket Organic", 1200, 4800),
        ("BigBasket Supermarket", 1800, 6500),
        ("DMart Hypermarket", 2200, 7500),
        ("Subway Fresh Sandwiches", 280, 750),
        ("McDonald's Burgers", 350, 1100),
        ("Mainland China Restaurant", 1500, 4500),
        ("Blue Tokai Coffee Roasters", 450, 1400)
    ],
    "Transport": [
        ("Uber Premier", 180, 950),
        ("Ola Cabs Auto", 80, 380),
        ("Shell Petrol Station", 1500, 3800),
        ("HP Fuel Outlet", 1200, 3200),
        ("Metro Transit Pass", 500, 1500),
        ("FASTag Highway Toll", 150, 850),
        ("IndiGo Flight Tickets", 3800, 14500),
        ("Air India Booking", 4500, 18500)
    ],
    "Utilities": [
        ("Electricity Board (BESCOM/TNEB)", 1400, 4200),
        ("Airtel Fiber Broadband", 1099, 1499),
        ("Jio Fiber 1Gbps", 999, 1999),
        ("Water Supply Board", 450, 1200),
        ("Bharat Gas LPG Cylinder", 950, 1150),
        ("Tata Power Green Tariff", 1800, 3500)
    ],
    "Shopping": [
        ("Amazon India Online", 650, 8500),
        ("Flipkart SuperStore", 850, 9200),
        ("Myntra Fashion Forward", 1200, 6500),
        ("Zara Clothing Store", 2400, 12500),
        ("H&M Apparel", 1500, 5800),
        ("Apple Store Electronics", 14900, 89000),
        ("Croma Electronics", 2500, 24000),
        ("Uniqlo Essentials", 1800, 7200),
        ("Decathlon Sports Gear", 950, 5400),
        ("IKEA Home Furnishing", 2800, 16500)
    ],
    "Entertainment": [
        ("Netflix 4K Ultra Plan", 649, 649),
        ("Spotify Premium Family", 179, 179),
        ("Amazon Prime Video Yearly", 1499, 1499),
        ("Disney+ Hotstar Super", 899, 1499),
        ("YouTube Premium Subscription", 189, 189),
        ("PVR Cinemas Dolby Atmos", 850, 2400),
        ("BookMyShow Live Events", 1200, 5000),
        ("Steam Games Studio", 999, 4500),
        ("Sony PlayStation Plus", 2999, 4999),
        ("Apple iCloud Storage", 219, 749)
    ],
    "Healthcare": [
        ("Apollo Pharmacy Essentials", 350, 2800),
        ("MedPlus Super Diagnostic", 450, 3500),
        ("Fortis Healthcare Consultation", 1200, 3500),
        ("Dental Care Clinic", 1500, 6500),
        ("Thyrocare Full Body Checkup", 1800, 4200),
        ("Tata 1mg Prescription", 650, 3200)
    ],
    "Education": [
        ("Coursera Pro Specialization", 2999, 4999),
        ("Udemy Technical Bootcamp", 499, 1999),
        ("Kindle Book Store", 299, 1200),
        ("Harvard Business Review Sub", 1800, 3600),
        ("O'Reilly Learning Platform", 2500, 5000)
    ],
    "Other": [
        ("Dry Cleaning Laundromat", 350, 1200),
        ("Urban Company Home Services", 650, 2800),
        ("Pet Grooming & Veterinary", 850, 3200),
        ("Charity & Disaster Relief Fund", 500, 5000)
    ]
}

PAYMENT_METHODS = ["UPI", "Credit Card", "Debit Card", "Net Banking"]

BENCHMARK_ASSETS = [
    {"symbol": "RELIANCE", "name": "Reliance Industries Ltd", "type": "STOCK", "price": 2980.50},
    {"symbol": "TCS", "name": "Tata Consultancy Services", "type": "STOCK", "price": 4210.00},
    {"symbol": "HDFCBANK", "name": "HDFC Bank Ltd", "type": "STOCK", "price": 1640.25},
    {"symbol": "INFY", "name": "Infosys Ltd", "type": "STOCK", "price": 1825.80},
    {"symbol": "ICICIBANK", "name": "ICICI Bank Ltd", "type": "STOCK", "price": 1180.40},
    {"symbol": "TATAMOTORS", "name": "Tata Motors Ltd", "type": "STOCK", "price": 995.00},
    {"symbol": "NIFTYBEES", "name": "Nippon India Nifty 50 ETF", "type": "ETF", "price": 272.30},
    {"symbol": "JUNIORBEES", "name": "Nippon India Nifty Next 50 ETF", "type": "ETF", "price": 745.80},
    {"symbol": "GOLDBEES", "name": "Nippon India Gold ETF", "type": "ETF", "price": 64.50},
    {"symbol": "MON100", "name": "Motilal Oswal Nasdaq 100 ETF", "type": "ETF", "price": 178.20},
    {"symbol": "PPFAS-FLEXI", "name": "Parag Parikh Flexi Cap Fund", "type": "MUTUAL_FUND", "price": 82.40},
    {"symbol": "MIRAE-LARGE", "name": "Mirae Asset Large Cap Fund", "type": "MUTUAL_FUND", "price": 114.60},
    {"symbol": "SBI-SMALL", "name": "SBI Small Cap Fund", "type": "MUTUAL_FUND", "price": 168.90},
    {"symbol": "HDFC-MIDCAP", "name": "HDFC Mid-Cap Opportunities Fund", "type": "MUTUAL_FUND", "price": 184.20},
    {"symbol": "BTC", "name": "Bitcoin Core Asset", "type": "CRYPTO", "price": 5420000.00},
    {"symbol": "ETH", "name": "Ethereum Native Token", "type": "CRYPTO", "price": 278000.00},
    {"symbol": "SOL", "name": "Solana High-Throughput", "type": "CRYPTO", "price": 14200.00},
    {"symbol": "SGB-2029", "name": "Sovereign Gold Bond Tranche", "type": "OTHER", "price": 7150.00}
]

GOAL_TEMPLATES = [
    ("6-Month Emergency Reserve", 400000.0, "Savings", 12),
    ("Tech Refresh: MacBook M-Series & Studio Display", 280000.0, "Technology", 6),
    ("Dream European Vacation (Swiss & Italy)", 350000.0, "Travel", 9),
    ("Apartment Down Payment Reserve", 1500000.0, "Housing", 36),
    ("Electric Vehicle (Tesla/Tata EV) Down Payment", 500000.0, "Vehicle", 18),
    ("Angel & Early-Stage Startup Fund", 1000000.0, "Investment", 24),
    ("Executive Leadership & MBA Program", 600000.0, "Education", 15),
    ("Luxury Watch Milestone Celebration", 220000.0, "Lifestyle", 8),
    ("Home Interior Renovation & Smart Automation", 450000.0, "Home", 14),
    ("Retirement Wealth Freedom Corpus", 5000000.0, "Retirement", 60)
]

def seed_database():
    print("==================================================")
    print("FINsight Benchmark Seeder Starting...")
    print("==================================================")

    # Recreate tables
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    db: Session = SessionLocal()

    try:
        # 1. Seed Investment Prices
        print("Seeding Benchmark Investment Prices...")
        for p in BENCHMARK_ASSETS:
            bench_price = InvestmentPrice(
                symbol=p["symbol"],
                name=p["name"],
                asset_type=p["type"],
                benchmark_price=p["price"],
                currency="INR"
            )
            db.add(bench_price)
        db.commit()

        # 2. Generate All Users (8 Core Personas + 45 Volume Expansion Users)
        all_user_configs = list(BENCHMARK_USERS)
        for i in range(1, EXTRA_USER_COUNT + 1):
            all_user_configs.append({
                "email": f"user{i}@benchmark.finsight.app",
                "name": f"Synthetic User {i:02d}",
                "password": "FinSight@2026",
                "role": "USER",
                "monthly_salary": float(random.randint(60, 220) * 1000),
                "bonus_months": [random.choice([3, 4, 10, 11])],
                "profile": random.choice(["saver", "average", "high_spender", "growth", "sub_heavy"])
            })

        created_users = []
        print(f"Creating {len(all_user_configs)} Users...")
        for u in all_user_configs:
            db_user = User(
                email=u["email"],
                name=u["name"],
                hashed_password=hash_password(u["password"]),
                role=u["role"]
            )
            db.add(db_user)
            db.flush()
            created_users.append((db_user, u))
        db.commit()

        # 3. Seed Transactions, Subscriptions, Goals, Investments
        all_transactions = []
        all_subscriptions = []
        all_goals = []
        all_investments = []

        end_date = date.today()
        start_date = end_date - relativedelta(months=14)

        print("Generating Benchmark Transactions (Target >= 8,000)...")
        for db_user, u_cfg in created_users:
            is_demo = (db_user.email == "demo@finsight.app")
            # Number of transactions: Demo gets ~600-800, core personas ~400-500, synthetic ~150-200
            num_txns = random.randint(650, 850) if is_demo else (random.randint(350, 500) if db_user.id <= 8 else random.randint(140, 210))

            cur_dt = start_date
            salary = u_cfg["monthly_salary"]

            # Generate Monthly Incomes
            while cur_dt <= end_date:
                # 1st of month salary
                sal_day = min(cur_dt.day, 28)
                sal_date = date(cur_dt.year, cur_dt.month, 1)
                all_transactions.append(Transaction(
                    user_id=db_user.id,
                    date=sal_date,
                    description="Monthly Corporate Payroll Credit",
                    merchant="TechCorp Global Systems",
                    amount=salary,
                    type="INCOME",
                    category="Income",
                    payment_method="Net Banking",
                    notes="Direct salary deposit"
                ))

                # Bonus month
                if cur_dt.month in u_cfg["bonus_months"]:
                    bonus_amt = round(salary * random.uniform(0.5, 1.2), 2)
                    all_transactions.append(Transaction(
                        user_id=db_user.id,
                        date=sal_date + timedelta(days=14),
                        description="Performance Bonus & Incentive Payout",
                        merchant="TechCorp Global Systems",
                        amount=bonus_amt,
                        type="INCOME",
                        category="Income",
                        payment_method="Net Banking",
                        notes="Annual appraisal performance incentive"
                    ))

                # Monthly Rent / Housing
                rent_amt = round(salary * 0.28, 2)
                all_transactions.append(Transaction(
                    user_id=db_user.id,
                    date=sal_date + timedelta(days=2),
                    description="Residential Apartment Rent Transfer",
                    merchant="Landlord Rent Transfer",
                    amount=rent_amt,
                    type="EXPENSE",
                    category="Housing",
                    payment_method="UPI",
                    notes="Monthly lease rent"
                ))

                cur_dt += relativedelta(months=1)

            # Generate Discretionary & Everyday Expense Transactions
            total_days = (end_date - start_date).days
            for _ in range(num_txns):
                offset = random.randint(0, total_days)
                txn_date = start_date + timedelta(days=offset)

                # Pick category with weighted probability
                cat = random.choices(
                    ["Food", "Transport", "Shopping", "Entertainment", "Utilities", "Healthcare", "Education", "Other"],
                    weights=[32, 22, 16, 12, 8, 5, 3, 2]
                )[0]

                merch_info = random.choice(MERCHANTS_BY_CATEGORY[cat])
                merch_name = merch_info[0]
                min_a = merch_info[1]
                max_a = merch_info[2]

                amt = round(random.uniform(min_a, max_a), 2)

                # Inject seasonal spending spikes (e.g. Oct Diwali/Shopping festival or Dec Holiday)
                if txn_date.month in [10, 12] and cat in ["Shopping", "Entertainment"]:
                    amt = round(amt * random.uniform(1.3, 2.2), 2)

                # Inject intentional statistical anomaly for demo/testing (~2-3 anomalies per active user)
                if is_demo and random.random() < 0.008:
                    amt = round(amt * 5.5 + 12000, 2)
                    merch_name = f"Luxury {merch_name}"

                pay_m = random.choice(PAYMENT_METHODS)

                all_transactions.append(Transaction(
                    user_id=db_user.id,
                    date=txn_date,
                    description=f"{merch_name} Payment",
                    merchant=merch_name,
                    amount=amt,
                    type="EXPENSE",
                    category=cat,
                    payment_method=pay_m,
                    notes=f"Transaction via {pay_m}"
                ))

        print(f"Bulk inserting {len(all_transactions)} Transactions...")
        # Bulk insert in chunks of 1000
        for i in range(0, len(all_transactions), 1000):
            db.bulk_save_objects(all_transactions[i:i+1000])
        db.commit()

        # 4. Generate Subscriptions (Target >= 500)
        print("Generating Benchmark Subscriptions (Target >= 500)...")
        sub_templates = [
            ("Netflix 4K Premium Plan", 649.0, "MONTHLY", "Entertainment"),
            ("Spotify Premium Duo", 179.0, "MONTHLY", "Entertainment"),
            ("Amazon Prime Annual", 1499.0, "YEARLY", "Entertainment"),
            ("YouTube Premium", 189.0, "MONTHLY", "Entertainment"),
            ("Disney+ Hotstar Super", 899.0, "YEARLY", "Entertainment"),
            ("Apple iCloud+ 200GB", 219.0, "MONTHLY", "Utilities"),
            ("Google One 2TB Cloud", 650.0, "MONTHLY", "Utilities"),
            ("Airtel Xstream Fiber", 1199.0, "MONTHLY", "Utilities"),
            ("ChatGPT Plus Subscription", 1999.0, "MONTHLY", "Education"),
            ("GitHub Copilot Individual", 850.0, "MONTHLY", "Education"),
            ("Cult.fit Fitness Pass", 14500.0, "YEARLY", "Healthcare"),
            ("Headspace Mindfulness", 1499.0, "YEARLY", "Healthcare"),
            ("Blinkit Delivery Pass", 99.0, "MONTHLY", "Food"),
            ("Swiggy One Membership", 299.0, "MONTHLY", "Food"),
            ("PlayStation Plus Deluxe", 4999.0, "YEARLY", "Entertainment"),
            ("The Economist Digital", 3500.0, "YEARLY", "Education")
        ]

        for db_user, u_cfg in created_users:
            is_demo = (db_user.email == "demo@finsight.app")
            count = random.randint(12, 16) if is_demo else random.randint(8, 14)

            chosen = random.sample(sub_templates, min(count, len(sub_templates)))
            for merch, amt, cycle, cat in chosen:
                next_d = date.today() + timedelta(days=random.randint(2, 28))
                st = random.choices(["ACTIVE", "ACTIVE", "ACTIVE", "PAUSED", "CANCELLED"], weights=[75, 10, 5, 5, 5])[0]

                all_subscriptions.append(Subscription(
                    user_id=db_user.id,
                    merchant=merch,
                    amount=amt,
                    billing_cycle=cycle,
                    next_billing_date=next_d,
                    category=cat,
                    status=st
                ))

            # Add an intentional duplicate subscription for demo user to showcase duplicate intelligence
            if is_demo:
                all_subscriptions.append(Subscription(
                    user_id=db_user.id,
                    merchant="Netflix Standard HD (Secondary Account)",
                    amount=499.0,
                    billing_cycle="MONTHLY",
                    next_billing_date=date.today() + timedelta(days=12),
                    category="Entertainment",
                    status="ACTIVE"
                ))

        print(f"Bulk inserting {len(all_subscriptions)} Subscriptions...")
        for i in range(0, len(all_subscriptions), 500):
            db.bulk_save_objects(all_subscriptions[i:i+500])
        db.commit()

        # 5. Generate Financial Goals (Target >= 1,000)
        print("Generating Benchmark Financial Goals (Target >= 1,000)...")
        for db_user, u_cfg in created_users:
            is_demo = (db_user.email == "demo@finsight.app")
            # 20-25 goals per user -> 53 * 22 ~= 1160+ goals
            g_count = random.randint(20, 26)

            for g_idx in range(g_count):
                tpl = GOAL_TEMPLATES[g_idx % len(GOAL_TEMPLATES)]
                name_prefix = tpl[0]
                target_a = round(tpl[1] * random.uniform(0.8, 1.4), -2)
                cat = tpl[2]
                months_ahead = tpl[3] + random.randint(-2, 6)

                pct = random.uniform(0.15, 0.92)
                cur_a = round(target_a * pct, 2)
                t_date = date.today() + relativedelta(months=max(1, months_ahead))

                all_goals.append(FinancialGoal(
                    user_id=db_user.id,
                    name=f"{name_prefix} #{g_idx+1}" if g_idx >= len(GOAL_TEMPLATES) else name_prefix,
                    target_amount=target_a,
                    current_amount=cur_a,
                    target_date=t_date,
                    category=cat
                ))

        print(f"Bulk inserting {len(all_goals)} Goals...")
        for i in range(0, len(all_goals), 500):
            db.bulk_save_objects(all_goals[i:i+500])
        db.commit()

        # 6. Generate Investments (Target >= 500)
        print("Generating Benchmark Investments (Target >= 500)...")
        for db_user, u_cfg in created_users:
            is_demo = (db_user.email == "demo@finsight.app")
            inv_count = random.randint(12, 16) if is_demo else random.randint(8, 12)

            sampled_assets = random.sample(BENCHMARK_ASSETS, min(inv_count, len(BENCHMARK_ASSETS)))
            for asset in sampled_assets:
                current_p = asset["price"]
                # Buy price with +- 25% variation
                buy_p = round(current_p * random.uniform(0.78, 1.15), 2)
                if asset["type"] == "CRYPTO":
                    qty = round(random.uniform(0.05, 1.8), 4)
                elif asset["type"] == "STOCK":
                    qty = float(random.randint(15, 180))
                else:
                    qty = float(random.randint(50, 600))

                all_investments.append(Investment(
                    user_id=db_user.id,
                    asset_name=asset["name"],
                    symbol=asset["symbol"],
                    asset_type=asset["type"],
                    quantity=qty,
                    average_buy_price=buy_p,
                    current_price=current_p
                ))

        print(f"Bulk inserting {len(all_investments)} Investments...")
        for i in range(0, len(all_investments), 500):
            db.bulk_save_objects(all_investments[i:i+500])
        db.commit()

        # 7. Run Anomaly and Insight Engine sync for Demo and Core users
        print("Running Deterministic Anomaly & Insights Sync for Core Users...")
        for db_user, _ in created_users[:8]:
            AnomalyService.detect_and_sync_anomalies(db, db_user.id)
            InsightsService.generate_and_sync_insights(db, db_user.id)

        # 8. Export CSV Benchmark Files to backend/data/
        print("Exporting Benchmark CSV data dumps to backend/data/ ...")
        
        # Users CSV
        with open(os.path.join(DATA_DIR, "users.csv"), "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["id", "email", "name", "role", "created_at"])
            for u in db.query(User).all():
                writer.writerow([u.id, u.email, u.name, u.role, u.created_at])

        # Transactions CSV
        with open(os.path.join(DATA_DIR, "transactions.csv"), "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["id", "user_id", "date", "description", "merchant", "amount", "type", "category", "payment_method", "notes"])
            for t in db.query(Transaction).all():
                writer.writerow([t.id, t.user_id, t.date, t.description, t.merchant, t.amount, t.type, t.category, t.payment_method, t.notes])

        # Subscriptions CSV
        with open(os.path.join(DATA_DIR, "subscriptions.csv"), "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["id", "user_id", "merchant", "amount", "billing_cycle", "next_billing_date", "category", "status"])
            for s in db.query(Subscription).all():
                writer.writerow([s.id, s.user_id, s.merchant, s.amount, s.billing_cycle, s.next_billing_date, s.category, s.status])

        # Goals CSV
        with open(os.path.join(DATA_DIR, "goals.csv"), "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["id", "user_id", "name", "target_amount", "current_amount", "target_date", "category"])
            for g in db.query(FinancialGoal).all():
                writer.writerow([g.id, g.user_id, g.name, g.target_amount, g.current_amount, g.target_date, g.category])

        # Investments CSV
        with open(os.path.join(DATA_DIR, "investments.csv"), "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["id", "user_id", "asset_name", "symbol", "asset_type", "quantity", "average_buy_price", "current_price"])
            for inv in db.query(Investment).all():
                writer.writerow([inv.id, inv.user_id, inv.asset_name, inv.symbol, inv.asset_type, inv.quantity, inv.average_buy_price, inv.current_price])

        total_txns = db.query(Transaction).count()
        total_subs = db.query(Subscription).count()
        total_goals = db.query(FinancialGoal).count()
        total_invs = db.query(Investment).count()
        total_users = db.query(User).count()

        print("==================================================")
        print("BENCHMARK SEED COMPLETE! SUMMARY STATS:")
        print(f"Users Seeded:         {total_users}")
        print(f"Transactions Seeded:  {total_txns} (Target >= 8,000)")
        print(f"Subscriptions Seeded: {total_subs} (Target >= 500)")
        print(f"Goals Seeded:         {total_goals} (Target >= 1,000)")
        print(f"Investments Seeded:   {total_invs} (Target >= 500)")
        print("Primary Benchmark Demo Account: demo@finsight.app / FinSight@2026")
        print("==================================================")

    finally:
        db.close()

if __name__ == "__main__":
    seed_database()
