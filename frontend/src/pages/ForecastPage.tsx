import React, { useState, useEffect } from 'react';
import {
  Info
} from 'lucide-react';
import {
  ResponsiveContainer, AreaChart, Area, XAxis, YAxis, Tooltip,
  Legend
} from 'recharts';

import { forecastApi } from '../services/api';
import type { ForecastResponse } from '../types';
import { formatCurrency } from '../lib/utils';
import { Card, CardHeader, CardTitle, CardDescription } from '../components/ui/Card';
import { Button } from '../components/ui/Button';
import { Badge } from '../components/ui/Badge';
import { Spinner } from '../components/ui/Spinner';
import { ErrorBanner } from '../components/ui/ErrorBanner';

export const ForecastPage: React.FC = () => {
  const [horizon, setHorizon] = useState<number>(3);
  const [forecast, setForecast] = useState<ForecastResponse | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const fetchForecast = async (horizonMonths: number) => {
    try {
      setIsLoading(true);
      setError(null);
      const data = await forecastApi.getForecast(horizonMonths);
      setForecast(data);
    } catch (err: any) {
      console.error('Failed to load forecast:', err);
      setError(err.message || 'Error generating cash flow forecast.');
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchForecast(horizon);
  }, [horizon]);

  if (isLoading && !forecast) {
    return (
      <div className="py-20 flex flex-col items-center justify-center gap-3">
        <Spinner size="lg" />
        <p className="text-sm text-slate-400">Computing deterministic rolling cash flow forecast...</p>
      </div>
    );
  }

  if (error || !forecast) {
    return <ErrorBanner message={error || 'Failed to generate forecast.'} onRetry={() => fetchForecast(horizon)} />;
  }

  const latestHistorical = forecast.historical_points[forecast.historical_points.length - 1];
  const finalProjected = forecast.forecast_points[forecast.forecast_points.length - 1];
  const netProjectedGrowth = finalProjected.projected_cumulative_balance - latestHistorical.projected_cumulative_balance;

  return (
    <div className="space-y-8 animate-fade-in">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h2 className="text-xl font-bold tracking-tight text-white">Cash Flow Forecasting</h2>
          <p className="text-xs text-slate-400">
            Deterministic weighted moving average projections with variance confidence envelopes
          </p>
        </div>

        {/* Horizon Selector */}
        <div className="flex items-center gap-1 bg-surface-card p-1 rounded-lg border border-surface-border self-start">
          {[3, 6].map((h) => (
            <button
              key={h}
              onClick={() => setHorizon(h)}
              className={`px-3 py-1.5 text-xs font-medium rounded-md transition-colors ${
                horizon === h
                  ? 'bg-primary text-white shadow-sm'
                  : 'text-slate-400 hover:text-slate-200'
              }`}
            >
              {h} Months Forecast
            </button>
          ))}
        </div>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-4 gap-4">
        <Card className="p-5">
          <div className="text-xs text-slate-400 mb-1 font-medium">Current Liquid Balance</div>
          <div className="text-2xl font-bold font-mono text-white">
            {formatCurrency(latestHistorical.projected_cumulative_balance)}
          </div>
          <p className="text-xs text-slate-500 mt-1">Starting baseline</p>
        </Card>

        <Card className="p-5">
          <div className="text-xs text-slate-400 mb-1 font-medium">
            Projected Balance ({finalProjected.month_label})
          </div>
          <div className="text-2xl font-bold font-mono text-emerald">
            {formatCurrency(finalProjected.projected_cumulative_balance)}
          </div>
          <p className="text-xs text-slate-500 mt-1 font-mono">
            {netProjectedGrowth >= 0 ? '+' : ''}{formatCurrency(netProjectedGrowth)} projected surplus
          </p>
        </Card>

        <Card className="p-5">
          <div className="text-xs text-slate-400 mb-1 font-medium">Avg Projected Savings</div>
          <div className="text-2xl font-bold font-mono text-purple-300">
            {formatCurrency(forecast.average_projected_monthly_savings)}/mo
          </div>
          <p className="text-xs text-slate-500 mt-1">Expected monthly retention</p>
        </Card>

        <Card className="p-5">
          <div className="text-xs text-slate-400 mb-1 font-medium">Model Confidence</div>
          <div className="text-2xl font-bold font-mono text-primary-light">
            {forecast.confidence_level}
          </div>
          <p className="text-xs text-slate-500 mt-1">6-month baseline backing</p>
        </Card>
      </div>

      {/* Main Forecast Chart Card */}
      <Card className="p-6">
        <CardHeader>
          <div>
            <div className="flex items-center gap-2">
              <CardTitle>Cumulative Balance & Cash Flow Trajectory</CardTitle>
              <Badge variant="primary" size="sm">
                Historical vs {horizon}M Projected
              </Badge>
            </div>
            <CardDescription>
              Solid line represents recorded historical balances; dashed section illustrates projected trajectory with upper/lower variance bounds
            </CardDescription>
          </div>
        </CardHeader>

        <div className="h-[320px] w-full pt-4">
          <ResponsiveContainer width="100%" height="100%">
            <AreaChart data={forecast.all_points} margin={{ top: 10, right: 20, left: -10, bottom: 0 }}>
              <defs>
                <linearGradient id="balanceGrad" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#3B82F6" stopOpacity={0.25} />
                  <stop offset="95%" stopColor="#3B82F6" stopOpacity={0} />
                </linearGradient>
              </defs>
              <XAxis dataKey="month_label" stroke="#475569" fontSize={11} tickLine={false} axisLine={{ stroke: '#1E293B' }} />
              <YAxis stroke="#475569" fontSize={11} tickLine={false} axisLine={{ stroke: '#1E293B' }} tickFormatter={(val) => `₹${(val/1000).toFixed(0)}k`} />
              <Tooltip
                contentStyle={{ backgroundColor: '#0F172A', borderColor: '#334155', borderRadius: '0.5rem', fontSize: '12px', color: '#F8FAFC' }}
                formatter={(val: any, name: any) => [formatCurrency(Number(val)), name]}
              />
              <Legend wrapperStyle={{ fontSize: '12px', paddingTop: '10px' }} />

              {/* Upper & Lower Variance Bounds */}
              <Area
                type="monotone"
                dataKey="upper_bound_balance"
                name="Upper Bound (+Variance)"
                stroke="#64748B"
                strokeDasharray="3 3"
                fill="none"
              />
              <Area
                type="monotone"
                dataKey="projected_cumulative_balance"
                name="Projected Balance"
                stroke="#3B82F6"
                strokeWidth={2.5}
                fill="url(#balanceGrad)"
              />
              <Area
                type="monotone"
                dataKey="lower_bound_balance"
                name="Lower Bound (-Variance)"
                stroke="#64748B"
                strokeDasharray="3 3"
                fill="none"
              />
            </AreaChart>
          </ResponsiveContainer>
        </div>

        {/* Methodology Note */}
        <div className="mt-6 p-3.5 bg-slate-900/90 rounded-lg border border-slate-800 flex items-start gap-3 text-xs text-slate-400">
          <Info className="w-4 h-4 text-primary shrink-0 mt-0.5" />
          <div>
            <span className="font-semibold text-slate-300">Methodology:</span> {forecast.methodology}
          </div>
        </div>
      </Card>

      {/* Projection Breakdown Table */}
      <Card className="p-0 overflow-hidden border-surface-border">
        <div className="p-4 border-b border-surface-border">
          <h3 className="text-sm font-semibold text-slate-200">Month-by-Month Projected Outflows & Inflows</h3>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm text-slate-300">
            <thead className="bg-slate-900/80 text-xs font-semibold text-slate-400 border-b border-surface-border select-none">
              <tr>
                <th className="py-3 px-4">Period</th>
                <th className="py-3 px-4">Status</th>
                <th className="py-3 px-4 text-right">Projected Income</th>
                <th className="py-3 px-4 text-right">Projected Expenses</th>
                <th className="py-3 px-4 text-right">Net Savings</th>
                <th className="py-3 px-4 text-right">Cumulative Balance</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-surface-border/60 font-mono text-xs">
              {forecast.all_points.map((p) => (
                <tr key={p.date} className={p.is_forecast ? 'bg-blue-950/20 hover:bg-blue-950/30' : 'hover:bg-slate-800/40'}>
                  <td className="py-3.5 px-4 font-sans font-medium text-slate-200">
                    {p.month_label}
                  </td>
                  <td className="py-3.5 px-4 font-sans">
                    <Badge variant={p.is_forecast ? 'primary' : 'neutral'} size="sm">
                      {p.is_forecast ? 'FORECAST' : 'ACTUAL'}
                    </Badge>
                  </td>
                  <td className="py-3.5 px-4 text-right text-emerald">
                    {formatCurrency(p.projected_income)}
                  </td>
                  <td className="py-3.5 px-4 text-right text-slate-300">
                    {formatCurrency(p.projected_expenses)}
                  </td>
                  <td className={`py-3.5 px-4 text-right font-semibold ${p.projected_savings >= 0 ? 'text-emerald' : 'text-rose'}`}>
                    {p.projected_savings >= 0 ? '+' : ''}{formatCurrency(p.projected_savings)}
                  </td>
                  <td className="py-3.5 px-4 text-right font-bold text-slate-100">
                    {formatCurrency(p.projected_cumulative_balance)}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Card>
    </div>
  );
};
