# FINsight
### *Personal Financial Intelligence Platform*

[![FastAPI](https://img.shields.io/badge/Backend-FastAPI%200.116-009688.svg?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/Frontend-React%2019%20%7C%20TypeScript-61DAFB.svg?logo=react&logoColor=black)](https://react.dev)
[![Tailwind CSS](https://img.shields.io/badge/Styles-Tailwind%20CSS%203.4-38B2AC.svg?logo=tailwind-css&logoColor=white)](https://tailwindcss.com)
[![Pytest](https://img.shields.io/badge/Tests-28%20Passed-success.svg?logo=pytest&logoColor=white)](https://pytest.org)
[![Docker](https://img.shields.io/badge/Docker-Ready-2496ED.svg?logo=docker&logoColor=white)](https://www.docker.com)

---

## Overview

**FINsight** is a production-quality, data-driven SaaS platform designed for personal financial intelligence. Rather than merely recording past transactions, FINsight transforms financial data into actionable intelligence through deterministic health scoring, cash flow forecasting, statistical anomaly detection, subscription tracking, goal pacing, portfolio valuation, and an AI-style deterministic financial copilot.

---

## Key Features

### 1. Intelligence Dashboard & KPIs
- **Real-Time Dynamic Metrics**: Current Balance, Monthly Income, Monthly Expenses, and Savings Rate with period-over-period percentage shifts and trend indicators computed directly from database records.
- **Cash Flow Intelligence**: Interactive Area chart with toggleable historical horizons (`7D`, `30D`, `3M`, `6M`, `12M`).
- **Spending Breakdown**: Donut chart visualizing expenditure distribution across 9 normalized categories.
- **Attention Center**: Real-time aggregation of statistical anomalies, subscription duplicate alerts, and goal milestones.

### 2. Transaction Management & Rule Suggestions
- **Deterministic Auto-Categorization**: Real-time keyword & merchant pattern matcher automatically proposing categories (e.g., *Swiggy* → `Food`, *Uber* → `Transport`, *Netflix* → `Entertainment`) with manual override capability.
- **Search & Multi-Dimensional Filtering**: Filter by date range, category, transaction type (`INCOME`/`EXPENSE`), payment method, and amount bounds.
- **Paginated Data Table**: High-performance pagination with responsive table views.

### 3. Multi-Period Analytics
- **Aggregation Horizons**: Monthly, Quarterly, and Yearly reporting views.
- **Category Growth**: Month-over-month category growth rate identification highlighting spending surges (`>15%`).
- **Merchant Concentration**: Top vendor rankings and spend volume.
- **Recurring vs Discretionary Ratio**: Structural overhead vs flexible lifestyle cash flow.

### 4. Subscription Intelligence & Duplicate Detection
- **Recurring Overhead Tracking**: Normalized monthly and annualized subscription costs.
- **Deterministic Duplicate Detection**: Identifies potential double-billing when similar merchant names and price profiles appear repeatedly across active services.
- **Renewal Timeline**: 30-day upcoming payment schedule.

### 5. Deterministic Financial Health Score (0–100)
- **5-Pillar Weighted Algorithm**:
  1. **Savings Rate (30% weight)**: Savings-to-income velocity.
  2. **Debt & Expense Coverage (20% weight)**: Operating expense burn rate.
  3. **Emergency Fund (20% weight)**: Months of living expenses covered in liquid capital.
  4. **Spending Stability (20% weight)**: Coefficient of variation ($CV = \sigma / \mu$) across historical billing cycles.
  5. **Recurring Commitments (10% weight)**: Fixed subscription load ratio.
- Actionable component explanations and educational analytics disclaimer.

### 6. Cash Flow Forecasting
- **Weighted Moving Average (WMA)**: Rolling 6-month historical cash flow forecasting with recency weights.
- **3-Month & 6-Month Horizons**: Projected balance, expected monthly savings, and variance confidence envelopes.

### 7. Statistical Anomaly Detection Engine
- **Z-Score Outlier Analysis**: Detects transactions exceeding $mean + 2\sigma$ per category baseline.
- **Confidence & Severity Classification**: Classifies outliers as `LOW`, `MEDIUM`, or `HIGH` with plain-English rationales.

### 8. Financial Copilot (Deterministic NLP Assistant)
- **0% Hallucination Architecture**: Natural language intent router querying database analytics services in real time.
- **Supported Query Capabilities**:
  - *"How much did I spend this month?"*
  - *"What are my biggest expenses?"*
  - *"Which subscriptions cost me the most?"*
  - *"How much am I saving?"*
  - *"What is my current financial health score?"*
  - *"Which category increased the most?"*
  - *"How much do I need to save monthly for my goal?"*
  - *"What anomalies or alerts do I have?"*
  - *"Forecast my balance in 3 months"*

---

## Tech Stack

| Layer | Technologies |
|---|---|
| **Frontend** | React 19, TypeScript, Vite, Tailwind CSS, Recharts, Lucide Icons, TanStack Query, React Router |
| **Backend** | Python 3.13 / 3.11, FastAPI, Pydantic v2, SQLAlchemy 2.0 ORM, PyJWT, Passlib, Bcrypt |
| **Database** | PostgreSQL (Production/Docker) & SQLite (Zero-config local development) |
| **Testing** | Pytest, FastAPI TestClient, SQLAlchemy Test Fixtures |
| **DevOps** | Docker, Multi-Stage Dockerfile, Docker Compose, Nginx |

---

## Project Structure

```
FINsight/
├── backend/
│   ├── app/
│   │   ├── main.py                  # FastAPI application entry point
│   │   ├── config.py                # Pydantic BaseSettings & environment variables
│   │   ├── database.py              # SQLAlchemy engine and session provider
│   │   ├── models/                  # SQLAlchemy ORM models (User, Transaction, etc.)
│   │   ├── schemas/                 # Pydantic v2 validation and response schemas
│   │   ├── routers/                 # API endpoint routers (/api/v1/...)
│   │   ├── services/                # Business logic & analytics calculation engines
│   │   ├── auth/                    # JWT authentication dependencies
│   │   └── utils/                   # Exceptions and currency/date formatters
│   ├── seed_benchmark.py            # Deterministic benchmark generator
│   ├── data/                        # Generated benchmark CSV data dumps
│   ├── tests/                       # Pytest test suite (28 test cases)
│   ├── requirements.txt
│   └── Dockerfile
│
├── frontend/
│   ├── src/
│   │   ├── components/              # Reusable UI cards, tables, buttons, modals
│   │   ├── layouts/                 # AppLayout, SidebarNav, TopNavbar, ProtectedRoute
│   │   ├── pages/                   # Dashboard, Transactions, Analytics, Copilot, etc.
│   │   ├── context/                 # AuthContext with persistent session state
│   │   ├── services/                # Axios API client bindings
│   │   ├── types/                   # TypeScript interfaces
│   │   ├── lib/                     # Currency, date, and math utilities
│   │   ├── App.tsx                  # React Router root
│   │   └── index.css                # Tailwind design tokens & dark theme
│   ├── package.json
│   ├── vite.config.ts
│   ├── tailwind.config.js
│   └── Dockerfile
│
├── docker-compose.yml               # PostgreSQL + Backend + Frontend composition
├── .env.example                     # Template environment variables
├── .gitignore
└── README.md
```

---

## Deterministic Benchmark Dataset

FINsight includes a synthetic dataset generated by `backend/seed_benchmark.py`:

- **13,240+ Transactions** spanning 14+ months
- **560+ Subscriptions**
- **1,200+ Financial Goals**
- **540+ Investment Holdings**
- **53 User Personas** (including *Excellent Saver*, *Average Spender*, *High Spender*, *Subscription Heavy*, *Freelancer*, *Growth Tech Professional*, *Investor*)

### Demo Account Credentials
- **Email:** `demo@finsight.app`
- **Password:** `FinSight@2026`

---

## Local Development Setup

### 1. Prerequisites
- Python 3.11+
- Node.js 18+ and npm 9+

### 2. Backend Setup
```bash
# Navigate to project root
cd "Project 2.0"

# Install Python requirements
pip install -r backend/requirements.txt

# Run the benchmark seed script (generates database and CSVs)
python backend/seed_benchmark.py

# Start the FastAPI backend server
uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --reload
```
API Documentation will be accessible at: `http://localhost:8000/docs`

### 3. Frontend Setup
```bash
# Navigate to frontend directory
cd frontend

# Install Node dependencies
npm install

# Start Vite development server
npm run dev
```
Web application will be accessible at: `http://localhost:5173`

---

## Running Automated Tests

The backend test suite verifies authentication, transaction isolation, analytics aggregation, health scoring, anomaly detection, forecasting, and copilot responses.

```bash
# Run pytest with verbose output
pytest backend/tests/ -v
```

A clean checkout should report all currently defined tests as passing.
The exact test count may change as the suite evolves, so verify the current
count locally before publishing release claims.

---

## Docker Deployment

To launch the full production-ready stack with PostgreSQL, FastAPI backend, and Nginx-served React frontend:

```bash
docker compose up --build
```

- **Frontend App**: `http://localhost:3000`
- **Backend API**: `http://localhost:8000`
- **PostgreSQL**: `localhost:5432`

---

## Environment Variables

Copy `.env.example` to `.env`. For local development, `JWT_SECRET` may be
left unset and FINsight will generate a random in-memory development secret.
For production, set a strong secret of at least 32 characters.

```env
APP_NAME=FINsight
APP_ENV=development
DATABASE_URL=sqlite:///./finsight.db
JWT_SECRET=CHANGE_ME_TO_A_LONG_RANDOM_SECRET
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=10080
CORS_ORIGINS=["http://localhost:5173", "http://localhost:3000", "http://127.0.0.1:5173", "http://127.0.0.1:3000"]
VITE_API_URL=http://localhost:8000/api/v1
```

---

## API Reference Overview

All endpoints are versioned under `/api/v1/`:

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/api/v1/auth/register` | Register user account |
| `POST` | `/api/v1/auth/login` | Authenticate & obtain JWT token |
| `GET` | `/api/v1/auth/me` | Fetch active user profile |
| `GET` | `/api/v1/transactions` | Paginated, filtered transactions list |
| `POST` | `/api/v1/transactions` | Create transaction record |
| `POST` | `/api/v1/transactions/suggest-category` | Auto-suggest category from merchant |
| `PATCH` | `/api/v1/transactions/{id}` | Update transaction |
| `DELETE` | `/api/v1/transactions/{id}` | Delete transaction |
| `GET` | `/api/v1/analytics/overview` | KPI overview (Balance, Income, Expenses, Savings Rate) |
| `GET` | `/api/v1/analytics/cash-flow` | Multi-period cash flow series |
| `GET` | `/api/v1/analytics/categories` | Category expenditure breakdown |
| `GET` | `/api/v1/analytics/merchants` | Top merchant expenditure rankings |
| `GET` | `/api/v1/subscriptions` | List subscriptions |
| `GET` | `/api/v1/subscriptions/summary` | Monthly/yearly totals & duplicate alerts |
| `GET` | `/api/v1/goals` | List financial goals and required monthly pacing |
| `GET` | `/api/v1/investments` | Portfolio valuation and asset allocation |
| `GET` | `/api/v1/health-score` | Deterministic 5-pillar health score (0–100) |
| `GET` | `/api/v1/forecast` | 3 & 6-month WMA cash flow projections |
| `GET` | `/api/v1/anomalies` | Statistical Z-score outlier alerts |
| `GET` | `/api/v1/insights` | Automated actionable insight feed |
| `POST` | `/api/v1/copilot/query` | Natural language deterministic financial copilot |

---

## Educational Analytics Disclaimer

*FINsight provides educational financial analytics, deterministic statistical modeling, and personal cash flow projections. It is not a registered investment advisor or financial advisory service.*

---

## License

This project is licensed under the MIT License.
