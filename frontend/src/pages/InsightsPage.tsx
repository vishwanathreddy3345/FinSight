import React, { useState, useEffect } from 'react';
import {
  ShieldAlert, RefreshCw, Check
} from 'lucide-react';
import { insightsApi, anomaliesApi } from '../services/api';
import type { InsightSummary, AnomalySummary } from '../types';
import { formatDate, formatCurrency } from '../lib/utils';
import { Card } from '../components/ui/Card';
import { Button } from '../components/ui/Button';
import { Badge } from '../components/ui/Badge';
import { Spinner } from '../components/ui/Spinner';
import { EmptyState } from '../components/ui/EmptyState';
import { ErrorBanner } from '../components/ui/ErrorBanner';

export const InsightsPage: React.FC = () => {
  const [insightData, setInsightData] = useState<InsightSummary | null>(null);
  const [anomalyData, setAnomalyData] = useState<AnomalySummary | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const fetchData = async () => {
    try {
      setIsLoading(true);
      setError(null);
      const [ins, anoms] = await Promise.all([
        insightsApi.getSummary(),
        anomaliesApi.getSummary()
      ]);
      setInsightData(ins);
      setAnomalyData(anoms);
    } catch (err: any) {
      console.error('Failed to load insights:', err);
      setError(err.message || 'Error loading financial insights.');
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, []);

  const handleMarkRead = async (id: number) => {
    try {
      await insightsApi.markRead(id);
      setInsightData((prev) => {
        if (!prev) return prev;
        const updated = prev.insights.map((i) => (i.id === id ? { ...i, is_read: true } : i));
        return {
          ...prev,
          unread_count: Math.max(0, prev.unread_count - 1),
          insights: updated
        };
      });
    } catch (err) {
      console.error('Failed to mark read:', err);
    }
  };

  if (isLoading && !insightData) {
    return (
      <div className="py-20 flex flex-col items-center justify-center gap-3">
        <Spinner size="lg" />
        <p className="text-sm text-slate-400">Evaluating automated spending triggers & pattern anomalies...</p>
      </div>
    );
  }

  return (
    <div className="space-y-8 animate-fade-in">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h2 className="text-xl font-bold tracking-tight text-white">Actionable Insights & Alerts</h2>
          <p className="text-xs text-slate-400">
            Automated intelligence rules triggered by your financial habits and cash flow shifts
          </p>
        </div>
        <Button onClick={fetchData} variant="outline" size="sm">
          <RefreshCw className="w-3.5 h-3.5 mr-1.5" /> Re-sync Insights
        </Button>
      </div>

      {error && <ErrorBanner message={error} onRetry={fetchData} />}

      {/* Statistical Anomaly Alerts Section */}
      {anomalyData && anomalyData.total_anomalies > 0 && (
        <Card className="p-6 border-amber-800/40 bg-gradient-to-r from-amber-950/20 to-slate-900">
          <div className="flex items-center gap-3 pb-4 border-b border-amber-800/30">
            <div className="p-2 rounded-lg bg-amber-500/10 text-amber">
              <ShieldAlert className="w-5 h-5" />
            </div>
            <div>
              <h3 className="text-base font-semibold text-amber-200">
                Statistical Outlier Anomalies ({anomalyData.total_anomalies})
              </h3>
              <p className="text-xs text-slate-300">
                Transactions that exceed 2 standard deviations from your historical category baseline
              </p>
            </div>
          </div>

          <div className="divide-y divide-amber-800/20 mt-3 space-y-2">
            {anomalyData.items.map((a) => (
              <div key={a.id} className="py-3 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                <div className="space-y-1">
                  <div className="flex items-center gap-2">
                    <Badge variant={a.severity === 'HIGH' ? 'danger' : 'warning'} size="sm">
                      {a.severity} SEVERITY
                    </Badge>
                    <span className="text-xs font-semibold text-slate-200">
                      {a.transaction?.merchant}
                    </span>
                    <span className="text-[11px] text-slate-400">
                      • {a.transaction?.category}
                    </span>
                  </div>
                  <p className="text-xs text-slate-300 leading-relaxed">{a.reason}</p>
                </div>

                {a.transaction && (
                  <div className="text-left sm:text-right shrink-0">
                    <div className="font-mono text-sm font-bold text-rose">
                      {formatCurrency(a.transaction.amount)}
                    </div>
                    <div className="text-[11px] text-slate-400">
                      {formatDate(a.transaction.date)}
                    </div>
                  </div>
                )}
              </div>
            ))}
          </div>
        </Card>
      )}

      {/* Main Insights Feed */}
      <div className="space-y-4">
        <div className="flex items-center justify-between">
          <h3 className="text-base font-semibold text-slate-200">Intelligence Feed</h3>
          {insightData && (
            <span className="text-xs text-slate-400">
              {insightData.unread_count} unread insight(s)
            </span>
          )}
        </div>

        {!insightData || insightData.insights.length === 0 ? (
          <EmptyState
            title="No insights generated"
            description="As you record more transactions across categories, FinSight's intelligence engine will automatically generate actionable advice."
          />
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {insightData.insights.map((ins) => (
              <Card
                key={ins.id}
                className={`p-5 flex flex-col justify-between transition-all ${
                  !ins.is_read
                    ? 'border-primary/40 bg-surface-card shadow-sm'
                    : 'opacity-80 bg-surface-card/60'
                }`}
              >
                <div className="space-y-3">
                  <div className="flex items-start justify-between gap-2">
                    <div className="flex items-center gap-2">
                      <Badge
                        variant={
                          ins.severity === 'SUCCESS'
                            ? 'success'
                            : ins.severity === 'WARNING'
                            ? 'warning'
                            : 'primary'
                        }
                        size="sm"
                      >
                        {ins.type.replace('_', ' ')}
                      </Badge>
                      {!ins.is_read && (
                        <span className="w-2 h-2 rounded-full bg-primary" />
                      )}
                    </div>

                    {!ins.is_read && (
                      <button
                        onClick={() => handleMarkRead(ins.id)}
                        className="text-xs text-slate-400 hover:text-white flex items-center gap-1"
                        title="Mark as read"
                      >
                        <Check className="w-3.5 h-3.5" /> Read
                      </button>
                    )}
                  </div>

                  <div>
                    <h4 className="text-sm font-semibold text-slate-100">{ins.title}</h4>
                    <p className="text-xs text-slate-300 leading-relaxed mt-1">{ins.description}</p>
                  </div>
                </div>

                <div className="pt-3 border-t border-surface-border/60 text-[11px] text-slate-500 font-mono mt-3">
                  Generated {formatDate(ins.created_at)}
                </div>
              </Card>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};
