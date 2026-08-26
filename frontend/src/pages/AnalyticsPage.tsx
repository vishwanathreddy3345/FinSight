import React, { useState, useEffect } from 'react';
import {
  CreditCard, Activity,
  ArrowUpRight, ArrowDownRight, Layers
} from 'lucide-react';
import {
  ResponsiveContainer, BarChart, Bar, XAxis, YAxis,
  Tooltip, Legend
} from 'recharts';

import { analyticsApi } from '../services/api';
import type { AnalyticsFullData } from '../types';
import { formatCurrency } from '../lib/utils';
import { Card, CardHeader, CardTitle, CardDescription } from '../components/ui/Card';
import { Badge } from '../components/ui/Badge';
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

export const AnalyticsPage: React.FC = () => {
  const [period, setPeriod] = useState<'monthly' | 'quarterly' | 'yearly'>('monthly');
  const [analytics, setAnalytics] = useState<AnalyticsFullData | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const fetchAnalytics = async (selectedPeriod: 'monthly' | 'quarterly' | 'yearly') => {
    try {
      setIsLoading(true);
      setError(null);
      const data = await analyticsApi.getFull(selectedPeriod);
      setAnalytics(data);
    } catch (err: any) {
      console.error('Failed to load full analytics:', err);
      setError(err.message || 'Error loading analytics.');
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchAnalytics(period);
  }, [period]);

  if (isLoading) {
    return (
      <div className="py-20 flex flex-col items-center justify-center gap-3">
        <Spinner size="lg" />
        <p className="text-sm text-slate-400">Aggregating multi-period intelligence metrics...</p>
      </div>
    );
  }

  if (error || !analytics) {
    return <ErrorBanner message={error || 'Failed to load analytics.'} onRetry={() => fetchAnalytics(period)} />;
  }

  return (
    <div className="space-y-8 animate-fade-in">
      {/* Top Header & Period Selector */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h2 className="text-xl font-bold tracking-tight text-white">Financial Analytics</h2>
          <p className="text-xs text-slate-400">
            Database aggregation across cash flow, category velocity, and merchant drivers
          </p>
        </div>

        {/* Period Selector Tabs */}
        <div className="flex items-center gap-1 bg-surface-card p-1 rounded-lg border border-surface-border self-start">
          {(['monthly', 'quarterly', 'yearly'] as const).map((p) => (
            <button
              key={p}
              onClick={() => setPeriod(p)}
              className={`px-3 py-1.5 text-xs font-medium rounded-md capitalize transition-colors ${
                period === p
                  ? 'bg-primary text-white shadow-sm'
                  : 'text-slate-400 hover:text-slate-200'
              }`}
            >
              {p}
            </button>
          ))}
        </div>
      </div>

      {/* Summary Stat Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <Card className="p-5">
          <div className="flex items-center justify-between text-xs text-slate-400 mb-2">
            <span>Average Transaction Size</span>
            <Activity className="w-4 h-4 text-primary" />
          </div>
          <div className="text-2xl font-bold font-mono text-white">
            {formatCurrency(analytics.average_transaction_size)}
          </div>
          <p className="text-xs text-slate-500 mt-1">Discretionary expense benchmark</p>
        </Card>

        <Card className="p-5">
          <div className="flex items-center justify-between text-xs text-slate-400 mb-2">
            <span>Fixed Recurring Outflow</span>
            <CreditCard className="w-4 h-4 text-purple-400" />
          </div>
          <div className="text-2xl font-bold font-mono text-purple-300">
            {formatCurrency(analytics.recurring_vs_discretionary.recurring)}
          </div>
          <p className="text-xs text-slate-500 mt-1">Monthly subscriptions & commitments</p>
        </Card>

        <Card className="p-5">
          <div className="flex items-center justify-between text-xs text-slate-400 mb-2">
            <span>Discretionary Outflow</span>
            <Layers className="w-4 h-4 text-emerald" />
          </div>
          <div className="text-2xl font-bold font-mono text-emerald">
            {formatCurrency(analytics.recurring_vs_discretionary.discretionary)}
          </div>
          <p className="text-xs text-slate-500 mt-1">Flexible lifestyle & day-to-day spending</p>
        </Card>
      </div>

      {/* Charts Grid: Income vs Expense & Category Growth */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* 1. Cash Flow Bar Chart */}
        <Card className="p-6">
          <CardHeader>
            <div>
              <CardTitle>Income vs Expenses Trend</CardTitle>
              <CardDescription>Rolling multi-month comparison</CardDescription>
            </div>
          </CardHeader>

          <div className="h-[280px] w-full pt-2">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={analytics.cash_flow} margin={{ top: 10, right: 10, left: -15, bottom: 0 }}>
                <XAxis dataKey="label" stroke="#475569" fontSize={11} tickLine={false} axisLine={{ stroke: '#1E293B' }} />
                <YAxis stroke="#475569" fontSize={11} tickLine={false} axisLine={{ stroke: '#1E293B' }} tickFormatter={(v) => `₹${v/1000}k`} />
                <Tooltip
                  contentStyle={{ backgroundColor: '#0F172A', borderColor: '#334155', borderRadius: '0.5rem', fontSize: '12px', color: '#F8FAFC' }}
                  formatter={(val: any) => [formatCurrency(Number(val)), '']}
                />
                <Legend wrapperStyle={{ fontSize: '12px', paddingTop: '10px' }} />
                <Bar dataKey="income" name="Income" fill="#10B981" radius={[4, 4, 0, 0]} />
                <Bar dataKey="expenses" name="Expenses" fill="#3B82F6" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </Card>

        {/* 2. Category Growth MoM */}
        <Card className="p-6">
          <CardHeader>
            <div>
              <CardTitle>Category Growth & Shift</CardTitle>
              <CardDescription>Month-over-month category growth rate</CardDescription>
            </div>
          </CardHeader>

          <div className="space-y-3 max-h-[280px] overflow-y-auto pr-2">
            {analytics.category_growth.map((cg) => {
              const isSurge = cg.growth_rate >= 15;
              const isReduction = cg.growth_rate <= -10;

              return (
                <div key={cg.category} className="p-3 rounded-lg bg-slate-900/60 border border-slate-800/80 flex items-center justify-between">
                  <div>
                    <div className="flex items-center gap-2">
                      <span className="w-2.5 h-2.5 rounded-full" style={{ backgroundColor: CATEGORY_COLORS[cg.category] || '#64748B' }} />
                      <span className="text-xs font-semibold text-slate-200">{cg.category}</span>
                    </div>
                    <p className="text-[11px] text-slate-400 mt-0.5">
                      Current: {formatCurrency(cg.current_period)} • Prev: {formatCurrency(cg.previous_period)}
                    </p>
                  </div>

                  <div className="text-right">
                    <span className={`inline-flex items-center text-xs font-mono font-bold px-2 py-0.5 rounded ${
                      isSurge ? 'bg-rose/10 text-rose border border-rose/30' : isReduction ? 'bg-emerald/10 text-emerald border border-emerald/30' : 'bg-slate-800 text-slate-300'
                    }`}>
                      {cg.growth_rate > 0 ? <ArrowUpRight className="w-3.5 h-3.5 mr-0.5" /> : <ArrowDownRight className="w-3.5 h-3.5 mr-0.5" />}
                      {cg.growth_rate > 0 ? '+' : ''}{cg.growth_rate.toFixed(1)}%
                    </span>
                  </div>
                </div>
              );
            })}
          </div>
        </Card>
      </div>

      {/* Lower Row: Category Spending Table & Top Merchants */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* 3. Category Spending Breakdown */}
        <Card className="p-6">
          <CardHeader>
            <div>
              <CardTitle>Spending by Category</CardTitle>
              <CardDescription>Total expenditure & percentage share</CardDescription>
            </div>
          </CardHeader>

          <div className="space-y-3">
            {analytics.categories.map((cat) => (
              <div key={cat.category} className="space-y-1">
                <div className="flex items-center justify-between text-xs">
                  <div className="flex items-center gap-2">
                    <span className="w-2 h-2 rounded-full" style={{ backgroundColor: CATEGORY_COLORS[cat.category] || '#64748B' }} />
                    <span className="font-medium text-slate-200">{cat.category}</span>
                    <span className="text-[10px] text-slate-500">({cat.transaction_count} txns)</span>
                  </div>
                  <span className="font-mono text-slate-200">
                    {formatCurrency(cat.amount)} <span className="text-slate-500">({cat.percentage}%)</span>
                  </span>
                </div>
                <div className="w-full bg-slate-800 rounded-full h-1.5 overflow-hidden">
                  <div
                    className="h-full rounded-full"
                    style={{
                      width: `${cat.percentage}%`,
                      backgroundColor: CATEGORY_COLORS[cat.category] || '#64748B'
                    }}
                  />
                </div>
              </div>
            ))}
          </div>
        </Card>

        {/* 4. Top Merchants Breakdown */}
        <Card className="p-6">
          <CardHeader>
            <div>
              <CardTitle>Top Merchants</CardTitle>
              <CardDescription>Primary vendors and spending concentration</CardDescription>
            </div>
          </CardHeader>

          <div className="divide-y divide-surface-border/60">
            {analytics.top_merchants.map((m, idx) => (
              <div key={m.merchant} className="py-3 flex items-center justify-between">
                <div className="flex items-center gap-3">
                  <span className="w-5 h-5 rounded-full bg-slate-800 text-slate-400 flex items-center justify-center text-[10px] font-bold">
                    {idx + 1}
                  </span>
                  <div>
                    <p className="text-xs font-medium text-slate-200">{m.merchant}</p>
                    <p className="text-[10px] text-slate-400">{m.category} • {m.transaction_count} purchases</p>
                  </div>
                </div>
                <span className="font-mono text-xs font-semibold text-slate-100">
                  {formatCurrency(m.amount)}
                </span>
              </div>
            ))}
          </div>
        </Card>
      </div>
    </div>
  );
};
