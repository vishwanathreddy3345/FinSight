import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import {
  TrendingUp, TrendingDown, Minus,
  CreditCard, ShieldAlert, Target, Sparkles,
  ShieldCheck, Activity, ArrowRight, AlertTriangle
} from 'lucide-react';
import {
  ResponsiveContainer, AreaChart, Area, XAxis, YAxis, Tooltip,
  PieChart, Pie, Cell
} from 'recharts';

import { analyticsApi, healthScoreApi, anomaliesApi, subscriptionsApi, goalsApi } from '../services/api';
import type { DashboardOverview, CashFlowDataPoint, CategorySpendingPoint, HealthScore, AnomalySummary, SubscriptionSummary, FinancialGoal } from '../types';
import { formatCurrency, formatDate } from '../lib/utils';
import { Card, CardHeader, CardTitle, CardDescription } from '../components/ui/Card';
import { Badge } from '../components/ui/Badge';
import { Button } from '../components/ui/Button';
import { Spinner } from '../components/ui/Spinner';
import { ErrorBanner } from '../components/ui/ErrorBanner';

const CATEGORY_COLORS: Record<string, string> = {
  Housing: '#3B82F6',
  Food: '#10B981',
  Transport: '#F59E0B',
  Shopping: '#EC4899',
  Entertainment: '#8B5CF6',
  Utilities: '#06B6D4',
  Healthcare: '#EF4444',
  Education: '#6366F1',
  Other: '#64748B'
};

export const DashboardPage: React.FC = () => {
  const [overview, setOverview] = useState<DashboardOverview | null>(null);
  const [cashFlow, setCashFlow] = useState<CashFlowDataPoint[]>([]);
  const [categories, setCategories] = useState<CategorySpendingPoint[]>([]);
  const [healthScore, setHealthScore] = useState<HealthScore | null>(null);
  const [anomalies, setAnomalies] = useState<AnomalySummary | null>(null);
  const [subSummary, setSubSummary] = useState<SubscriptionSummary | null>(null);
  const [goals, setGoals] = useState<FinancialGoal[]>([]);

  const [cashFlowPeriod, setCashFlowPeriod] = useState<string>('6m');
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const fetchDashboardData = async () => {
    try {
      setIsLoading(true);
      setError(null);

      const [
        overviewData,
        cashFlowData,
        catData,
        healthData,
        anomData,
        subData,
        goalsData
      ] = await Promise.all([
        analyticsApi.getOverview(),
        analyticsApi.getCashFlow(cashFlowPeriod),
        analyticsApi.getCategories('monthly'),
        healthScoreApi.getScore(),
        anomaliesApi.getSummary(),
        subscriptionsApi.getSummary(),
        goalsApi.list()
      ]);

      setOverview(overviewData);
      setCashFlow(cashFlowData);
      setCategories(catData);
      setHealthScore(healthData);
      setAnomalies(anomData);
      setSubSummary(subData);
      setGoals(goalsData.slice(0, 3));
    } catch (err: any) {
      console.error('Failed to load dashboard:', err);
      setError(err.message || 'Could not load dashboard metrics from the database.');
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchDashboardData();
  }, []);

  const handlePeriodChange = async (p: string) => {
    setCashFlowPeriod(p);
    try {
      const data = await analyticsApi.getCashFlow(p);
      setCashFlow(data);
    } catch (err) {
      console.error('Failed to update cash flow period:', err);
    }
  };

  if (isLoading) {
    return (
      <div className="py-20 flex flex-col items-center justify-center gap-3">
        <Spinner size="lg" />
        <p className="text-sm text-slate-400">Computing financial intelligence from database records...</p>
      </div>
    );
  }

  if (error || !overview) {
    return (
      <div className="space-y-4">
        <ErrorBanner message={error || 'Failed to load dashboard metrics.'} onRetry={fetchDashboardData} />
      </div>
    );
  }

  return (
    <div className="space-y-8 animate-fade-in">
      {/* 1. Top KPI Metric Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {/* Balance Card */}
        <Card className="p-5 border-surface-border/80 hover:border-slate-700 transition-colors">
          <div className="flex items-center justify-between text-xs text-slate-400 font-medium mb-2">
            <span>{overview.current_balance.label}</span>
            <div className="p-1.5 rounded-lg bg-blue-500/10 text-primary">
              <Activity className="w-4 h-4" />
            </div>
          </div>
          <div className="text-2xl font-bold tracking-tight text-white font-mono">
            {formatCurrency(overview.current_balance.current_value)}
          </div>
          <div className="flex items-center gap-1.5 mt-2 text-xs">
            <span className={overview.current_balance.trend === 'UP' ? 'text-emerald flex items-center' : 'text-slate-400 flex items-center'}>
              {overview.current_balance.trend === 'UP' ? <TrendingUp className="w-3.5 h-3.5 mr-0.5" /> : <Minus className="w-3.5 h-3.5 mr-0.5" />}
              {overview.current_balance.change_percentage}%
            </span>
            <span className="text-slate-500">vs previous cycle</span>
          </div>
        </Card>

        {/* Monthly Income Card */}
        <Card className="p-5 border-surface-border/80 hover:border-slate-700 transition-colors">
          <div className="flex items-center justify-between text-xs text-slate-400 font-medium mb-2">
            <span>{overview.monthly_income.label}</span>
            <div className="p-1.5 rounded-lg bg-emerald/10 text-emerald">
              <TrendingUp className="w-4 h-4" />
            </div>
          </div>
          <div className="text-2xl font-bold tracking-tight text-emerald font-mono">
            {formatCurrency(overview.monthly_income.current_value)}
          </div>
          <div className="flex items-center gap-1.5 mt-2 text-xs">
            <span className={overview.monthly_income.trend === 'UP' ? 'text-emerald flex items-center' : 'text-amber flex items-center'}>
              {overview.monthly_income.trend === 'UP' ? <TrendingUp className="w-3.5 h-3.5 mr-0.5" /> : <TrendingDown className="w-3.5 h-3.5 mr-0.5" />}
              {overview.monthly_income.change_percentage}%
            </span>
            <span className="text-slate-500">vs previous month</span>
          </div>
        </Card>

        {/* Monthly Expenses Card */}
        <Card className="p-5 border-surface-border/80 hover:border-slate-700 transition-colors">
          <div className="flex items-center justify-between text-xs text-slate-400 font-medium mb-2">
            <span>{overview.monthly_expenses.label}</span>
            <div className="p-1.5 rounded-lg bg-rose/10 text-rose">
              <CreditCard className="w-4 h-4" />
            </div>
          </div>
          <div className="text-2xl font-bold tracking-tight text-white font-mono">
            {formatCurrency(overview.monthly_expenses.current_value)}
          </div>
          <div className="flex items-center gap-1.5 mt-2 text-xs">
            <span className={overview.monthly_expenses.trend === 'DOWN' ? 'text-emerald flex items-center' : 'text-amber flex items-center'}>
              {overview.monthly_expenses.trend === 'DOWN' ? <TrendingDown className="w-3.5 h-3.5 mr-0.5" /> : <TrendingUp className="w-3.5 h-3.5 mr-0.5" />}
              {overview.monthly_expenses.change_percentage}%
            </span>
            <span className="text-slate-500">vs previous month</span>
          </div>
        </Card>

        {/* Savings Rate Card */}
        <Card className="p-5 border-surface-border/80 hover:border-slate-700 transition-colors">
          <div className="flex items-center justify-between text-xs text-slate-400 font-medium mb-2">
            <span>{overview.savings_rate.label}</span>
            <div className="p-1.5 rounded-lg bg-purple-500/10 text-purple-400">
              <Target className="w-4 h-4" />
            </div>
          </div>
          <div className="text-2xl font-bold tracking-tight text-purple-300 font-mono">
            {overview.savings_rate.current_value.toFixed(1)}%
          </div>
          <div className="flex items-center gap-1.5 mt-2 text-xs">
            <span className={overview.savings_rate.trend === 'UP' ? 'text-emerald flex items-center' : 'text-amber flex items-center'}>
              {overview.savings_rate.trend === 'UP' ? '+' : ''}{overview.savings_rate.change_percentage}%
            </span>
            <span className="text-slate-500">rate shift</span>
          </div>
        </Card>
      </div>

      {/* 2. Main Analytics Charts: Cash Flow & Spending Breakdown */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* A. Cash Flow Chart (2 cols) */}
        <Card className="lg:col-span-2 p-6 flex flex-col justify-between">
          <div>
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pb-4 border-b border-surface-border/60">
              <div>
                <h3 className="text-base font-semibold text-slate-100">Cash Flow Intelligence</h3>
                <p className="text-xs text-slate-400">Income vs Expenses over time</p>
              </div>

              {/* Period Selector Tabs */}
              <div className="flex items-center gap-1 bg-slate-900/80 p-1 rounded-lg border border-slate-800 self-start">
                {['7d', '30d', '3m', '6m', '12m'].map((p) => (
                  <button
                    key={p}
                    onClick={() => handlePeriodChange(p)}
                    className={`px-2.5 py-1 text-xs font-medium rounded-md transition-colors ${
                      cashFlowPeriod === p
                        ? 'bg-primary text-white shadow-sm'
                        : 'text-slate-400 hover:text-slate-200'
                    }`}
                  >
                    {p.toUpperCase()}
                  </button>
                ))}
              </div>
            </div>

            {/* Area Chart */}
            <div className="h-[280px] w-full pt-4">
              <ResponsiveContainer width="100%" height="100%">
                <AreaChart data={cashFlow} margin={{ top: 10, right: 10, left: -15, bottom: 0 }}>
                  <defs>
                    <linearGradient id="incomeGrad" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor="#10B981" stopOpacity={0.25} />
                      <stop offset="95%" stopColor="#10B981" stopOpacity={0} />
                    </linearGradient>
                    <linearGradient id="expenseGrad" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor="#3B82F6" stopOpacity={0.25} />
                      <stop offset="95%" stopColor="#3B82F6" stopOpacity={0} />
                    </linearGradient>
                  </defs>
                  <XAxis
                    dataKey="label"
                    stroke="#475569"
                    fontSize={11}
                    tickLine={false}
                    axisLine={{ stroke: '#1E293B' }}
                  />
                  <YAxis
                    stroke="#475569"
                    fontSize={11}
                    tickLine={false}
                    axisLine={{ stroke: '#1E293B' }}
                    tickFormatter={(val) => `₹${val >= 1000 ? `${(val/1000).toFixed(0)}k` : val}`}
                  />
                  <Tooltip
                    contentStyle={{
                      backgroundColor: '#0F172A',
                      borderColor: '#334155',
                      borderRadius: '0.5rem',
                      fontSize: '12px',
                      color: '#F8FAFC'
                    }}
                    formatter={(value: any) => [formatCurrency(Number(value)), '']}
                  />
                  <Area
                    type="monotone"
                    dataKey="income"
                    name="Income"
                    stroke="#10B981"
                    strokeWidth={2}
                    fillOpacity={1}
                    fill="url(#incomeGrad)"
                  />
                  <Area
                    type="monotone"
                    dataKey="expenses"
                    name="Expenses"
                    stroke="#3B82F6"
                    strokeWidth={2}
                    fillOpacity={1}
                    fill="url(#expenseGrad)"
                  />
                </AreaChart>
              </ResponsiveContainer>
            </div>
          </div>

          <div className="flex items-center justify-between pt-3 border-t border-surface-border/60 text-xs text-slate-400">
            <div className="flex items-center gap-4">
              <span className="flex items-center gap-1.5">
                <span className="w-2.5 h-2.5 rounded-full bg-emerald inline-block" /> Income
              </span>
              <span className="flex items-center gap-1.5">
                <span className="w-2.5 h-2.5 rounded-full bg-primary inline-block" /> Expenses
              </span>
            </div>
            <Link to="/analytics" className="text-primary hover:underline flex items-center gap-1">
              Deep Analytics <ArrowRight className="w-3.5 h-3.5" />
            </Link>
          </div>
        </Card>

        {/* B. Spending Breakdown Donut (1 col) */}
        <Card className="p-6 flex flex-col justify-between">
          <div>
            <div className="flex items-center justify-between pb-3 border-b border-surface-border/60">
              <div>
                <h3 className="text-base font-semibold text-slate-100">Spending Breakdown</h3>
                <p className="text-xs text-slate-400">Monthly category distribution</p>
              </div>
            </div>

            <div className="h-[210px] w-full relative flex items-center justify-center my-2">
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie
                    data={categories}
                    dataKey="amount"
                    nameKey="category"
                    cx="50%"
                    cy="50%"
                    innerRadius={55}
                    outerRadius={80}
                    paddingAngle={3}
                  >
                    {categories.map((entry) => (
                      <Cell
                        key={`cell-${entry.category}`}
                        fill={CATEGORY_COLORS[entry.category] || '#64748B'}
                      />
                    ))}
                  </Pie>
                  <Tooltip
                    contentStyle={{
                      backgroundColor: '#0F172A',
                      borderColor: '#334155',
                      borderRadius: '0.5rem',
                      fontSize: '12px',
                      color: '#F8FAFC'
                    }}
                    formatter={(value: any) => [formatCurrency(Number(value)), '']}
                  />
                </PieChart>
              </ResponsiveContainer>
            </div>

            {/* Top Categories Legend List */}
            <div className="space-y-1.5 max-h-[110px] overflow-y-auto pr-1">
              {categories.slice(0, 4).map((cat) => (
                <div key={cat.category} className="flex items-center justify-between text-xs">
                  <div className="flex items-center gap-2">
                    <span
                      className="w-2 h-2 rounded-full shrink-0"
                      style={{ backgroundColor: CATEGORY_COLORS[cat.category] || '#64748B' }}
                    />
                    <span className="text-slate-300 truncate max-w-[110px]">{cat.category}</span>
                  </div>
                  <div className="font-mono text-slate-200">
                    {formatCurrency(cat.amount)} ({cat.percentage}%)
                  </div>
                </div>
              ))}
            </div>
          </div>

          <div className="pt-3 border-t border-surface-border/60 text-center">
            <Link to="/transactions" className="text-xs text-primary hover:underline flex items-center justify-center gap-1">
              View All Transactions <ArrowRight className="w-3.5 h-3.5" />
            </Link>
          </div>
        </Card>
      </div>

      {/* 3. Lower Row: Financial Health Score & Attention Center */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* C. Financial Health Score (1 col) */}
        {healthScore && (
          <Card className="p-6 flex flex-col justify-between bg-gradient-to-b from-slate-900 to-surface-card border-surface-border">
            <div>
              <div className="flex items-center justify-between pb-3 border-b border-surface-border/60">
                <div>
                  <h3 className="text-base font-semibold text-slate-100">Financial Health</h3>
                  <p className="text-xs text-slate-400">Deterministic 0–100 Algorithm</p>
                </div>
                <Badge
                  variant={
                    healthScore.rating === 'EXCELLENT'
                      ? 'success'
                      : healthScore.rating === 'GOOD'
                      ? 'primary'
                      : 'warning'
                  }
                >
                  {healthScore.rating}
                </Badge>
              </div>

              {/* Large Score Indicator */}
              <div className="flex items-baseline gap-2 my-4">
                <span className="text-4xl font-extrabold text-white font-mono tracking-tight">
                  {healthScore.overall_score.toFixed(0)}
                </span>
                <span className="text-slate-500 text-sm font-medium">/ 100</span>
              </div>

              {/* 5 Component Pillars */}
              <div className="space-y-2.5">
                {healthScore.components.map((c) => (
                  <div key={c.key} className="space-y-1">
                    <div className="flex items-center justify-between text-xs">
                      <span className="text-slate-300">{c.name}</span>
                      <span className="font-mono text-slate-200">{c.score.toFixed(0)}/100</span>
                    </div>
                    <div className="w-full bg-slate-800 rounded-full h-1.5 overflow-hidden">
                      <div
                        className={`h-full rounded-full transition-all duration-500 ${
                          c.score >= 80
                            ? 'bg-emerald'
                            : c.score >= 60
                            ? 'bg-primary'
                            : 'bg-amber'
                        }`}
                        style={{ width: `${c.score}%` }}
                      />
                    </div>
                  </div>
                ))}
              </div>
            </div>

            <div className="pt-4 border-t border-surface-border/60">
              <p className="text-[11px] text-slate-400 line-clamp-2">
                {healthScore.summary}
              </p>
              <p className="text-[10px] text-slate-500 italic mt-1.5">
                {healthScore.disclaimer}
              </p>
            </div>
          </Card>
        )}

        {/* D. Attention Center & Anomalies (2 cols) */}
        <Card className="lg:col-span-2 p-6 flex flex-col justify-between">
          <div>
            <div className="flex items-center justify-between pb-3 border-b border-surface-border/60">
              <div className="flex items-center gap-2">
                <div className="p-1.5 rounded-lg bg-amber/10 text-amber">
                  <ShieldAlert className="w-4 h-4" />
                </div>
                <div>
                  <h3 className="text-base font-semibold text-slate-100">Attention Center</h3>
                  <p className="text-xs text-slate-400">Statistical anomalies & subscription flags</p>
                </div>
              </div>
              <Link to="/insights" className="text-xs text-primary hover:underline flex items-center gap-1">
                View All <ArrowRight className="w-3.5 h-3.5" />
              </Link>
            </div>

            {/* List of Attention Items */}
            <div className="divide-y divide-surface-border/60 mt-3 space-y-2">
              {/* Duplicate Subscriptions Alert */}
              {subSummary?.potential_duplicates && subSummary.potential_duplicates.length > 0 && (
                <div className="py-2.5 flex items-start gap-3 bg-amber-950/20 p-3 rounded-lg border border-amber-800/40">
                  <AlertTriangle className="w-4 h-4 text-amber shrink-0 mt-0.5" />
                  <div className="space-y-0.5">
                    <p className="text-xs font-semibold text-amber-200">
                      Potential Duplicate Subscription
                    </p>
                    <p className="text-xs text-slate-300">
                      {subSummary.potential_duplicates[0].message}
                    </p>
                  </div>
                </div>
              )}

              {/* Anomaly Records */}
              {anomalies && anomalies.items.length > 0 ? (
                anomalies.items.slice(0, 3).map((anom) => (
                  <div key={anom.id} className="py-3 flex items-start justify-between gap-3">
                    <div className="space-y-0.5">
                      <div className="flex items-center gap-2">
                        <Badge variant={anom.severity === 'HIGH' ? 'danger' : 'warning'} size="sm">
                          {anom.severity} ANOMALY
                        </Badge>
                        <span className="text-xs font-medium text-slate-200">
                          {anom.transaction?.merchant || 'Unusual Outflow'}
                        </span>
                      </div>
                      <p className="text-xs text-slate-400 leading-relaxed mt-1">
                        {anom.reason}
                      </p>
                    </div>
                    {anom.transaction && (
                      <div className="text-right shrink-0">
                        <p className="text-xs font-mono font-bold text-rose">
                          {formatCurrency(anom.transaction.amount)}
                        </p>
                        <p className="text-[10px] text-slate-500">
                          {formatDate(anom.transaction.date)}
                        </p>
                      </div>
                    )}
                  </div>
                ))
              ) : (
                <div className="py-8 text-center text-xs text-slate-400 flex items-center justify-center gap-2">
                  <ShieldCheck className="w-4 h-4 text-emerald" />
                  No unusual spending anomalies detected. All transactions align with your historical baseline.
                </div>
              )}
            </div>
          </div>

          <div className="pt-3 border-t border-surface-border/60 flex items-center justify-between text-xs text-slate-400">
            <span>Powered by deterministic statistical Z-score baseline models.</span>
            <Link to="/copilot" className="text-primary hover:underline flex items-center gap-1 font-medium">
              Ask Copilot About Anomalies <Sparkles className="w-3.5 h-3.5" />
            </Link>
          </div>
        </Card>
      </div>

      {/* 4. Bottom Row: Upcoming Recurring Payments & Financial Goals */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* E. Upcoming Recurring Payments */}
        <Card className="p-6">
          <div className="flex items-center justify-between pb-3 border-b border-surface-border/60">
            <div>
              <h3 className="text-base font-semibold text-slate-100">Upcoming Recurring Payments</h3>
              <p className="text-xs text-slate-400">Scheduled subscription renewals</p>
            </div>
            <Link to="/subscriptions" className="text-xs text-primary hover:underline flex items-center gap-1">
              Manage Subscriptions <ArrowRight className="w-3.5 h-3.5" />
            </Link>
          </div>

          <div className="divide-y divide-surface-border/60 mt-3">
            {subSummary && subSummary.upcoming_payments.length > 0 ? (
              subSummary.upcoming_payments.slice(0, 4).map((sub) => (
                <div key={sub.id} className="py-2.5 flex items-center justify-between">
                  <div className="space-y-0.5">
                    <p className="text-xs font-medium text-slate-200">{sub.merchant}</p>
                    <p className="text-[11px] text-slate-400">{sub.billing_cycle} • Next: {formatDate(sub.next_billing_date)}</p>
                  </div>
                  <span className="font-mono text-xs font-semibold text-slate-100">
                    {formatCurrency(sub.amount)}
                  </span>
                </div>
              ))
            ) : (
              <p className="py-6 text-center text-xs text-slate-400">No upcoming subscriptions recorded.</p>
            )}
          </div>
        </Card>

        {/* F. Financial Goals Progress */}
        <Card className="p-6">
          <div className="flex items-center justify-between pb-3 border-b border-surface-border/60">
            <div>
              <h3 className="text-base font-semibold text-slate-100">Financial Goals</h3>
              <p className="text-xs text-slate-400">Active milestone targets & pace</p>
            </div>
            <Link to="/goals" className="text-xs text-primary hover:underline flex items-center gap-1">
              All Goals <ArrowRight className="w-3.5 h-3.5" />
            </Link>
          </div>

          <div className="space-y-4 mt-3">
            {goals.length > 0 ? (
              goals.map((g) => (
                <div key={g.id} className="space-y-1.5">
                  <div className="flex items-center justify-between text-xs">
                    <span className="font-medium text-slate-200">{g.name}</span>
                    <span className="font-mono text-slate-300">
                      {formatCurrency(g.current_amount)} / {formatCurrency(g.target_amount)} ({g.progress_percentage}%)
                    </span>
                  </div>
                  <div className="w-full bg-slate-800 rounded-full h-2 overflow-hidden">
                    <div
                      className="bg-primary h-full rounded-full transition-all duration-500"
                      style={{ width: `${Math.min(100, g.progress_percentage)}%` }}
                    />
                  </div>
                </div>
              ))
            ) : (
              <p className="py-6 text-center text-xs text-slate-400">No active goals configured yet.</p>
            )}
          </div>
        </Card>
      </div>
    </div>
  );
};
