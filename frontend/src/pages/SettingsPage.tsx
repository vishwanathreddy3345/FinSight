import React from 'react';
import {
  Database, Info, Cpu, CheckCircle2
} from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { formatDate } from '../lib/utils';
import { Card, CardHeader, CardTitle, CardDescription } from '../components/ui/Card';
import { Badge } from '../components/ui/Badge';

export const SettingsPage: React.FC = () => {
  const { user } = useAuth();

  return (
    <div className="space-y-8 max-w-4xl animate-fade-in">
      {/* Header */}
      <div>
        <h2 className="text-xl font-bold tracking-tight text-white">System & Profile Settings</h2>
        <p className="text-xs text-slate-400">
          Account details, deterministic intelligence engine configuration, and deployment metadata
        </p>
      </div>

      {/* User Profile Card */}
      <Card className="p-6">
        <CardHeader>
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-full bg-primary/20 border border-primary/40 text-primary flex items-center justify-center font-bold text-base">
              {user?.name ? user.name.charAt(0).toUpperCase() : 'U'}
            </div>
            <div>
              <CardTitle>User Profile</CardTitle>
              <CardDescription>Active authenticated account session</CardDescription>
            </div>
          </div>
          <Badge variant="primary">{user?.role || 'USER'}</Badge>
        </CardHeader>

        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 text-xs">
          <div className="p-3 bg-slate-900/80 rounded-lg border border-slate-800 space-y-1">
            <span className="text-slate-400 font-medium">Account Name</span>
            <p className="text-sm font-semibold text-slate-100">{user?.name}</p>
          </div>

          <div className="p-3 bg-slate-900/80 rounded-lg border border-slate-800 space-y-1">
            <span className="text-slate-400 font-medium">Email Address</span>
            <p className="text-sm font-semibold text-slate-100 font-mono">{user?.email}</p>
          </div>

          <div className="p-3 bg-slate-900/80 rounded-lg border border-slate-800 space-y-1">
            <span className="text-slate-400 font-medium">Account ID</span>
            <p className="text-sm font-mono text-slate-300">USR-{user?.id}</p>
          </div>

          <div className="p-3 bg-slate-900/80 rounded-lg border border-slate-800 space-y-1">
            <span className="text-slate-400 font-medium">Member Since</span>
            <p className="text-sm text-slate-300">{formatDate(user?.created_at || new Date().toISOString())}</p>
          </div>
        </div>
      </Card>

      {/* Benchmark Dataset Credentials Card */}
      <Card className="p-6 bg-gradient-to-r from-blue-950/20 to-slate-900 border-blue-800/40">
        <CardHeader>
          <div className="flex items-center gap-3">
            <div className="p-2 rounded-lg bg-blue-500/10 text-primary">
              <Database className="w-5 h-5" />
            </div>
            <div>
              <CardTitle>Benchmark Portfolio Master Account</CardTitle>
              <CardDescription>Pre-seeded portfolio-grade financial dataset</CardDescription>
            </div>
          </div>
        </CardHeader>

        <div className="space-y-3 text-xs">
          <p className="text-slate-300">
            FINsight comes pre-loaded with an extensive deterministic benchmark dataset containing:
          </p>
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 font-mono">
            <div className="p-2.5 bg-slate-900 rounded-lg border border-slate-800 text-center">
              <span className="text-slate-400 text-[10px] block">TRANSACTIONS</span>
              <span className="text-base font-bold text-white">13,249+</span>
            </div>
            <div className="p-2.5 bg-slate-900 rounded-lg border border-slate-800 text-center">
              <span className="text-slate-400 text-[10px] block">SUBSCRIPTIONS</span>
              <span className="text-base font-bold text-white">568+</span>
            </div>
            <div className="p-2.5 bg-slate-900 rounded-lg border border-slate-800 text-center">
              <span className="text-slate-400 text-[10px] block">GOALS</span>
              <span className="text-base font-bold text-white">1,205+</span>
            </div>
            <div className="p-2.5 bg-slate-900 rounded-lg border border-slate-800 text-center">
              <span className="text-slate-400 text-[10px] block">INVESTMENTS</span>
              <span className="text-base font-bold text-white">540+</span>
            </div>
          </div>

          <div className="p-3 bg-slate-900 rounded-lg border border-slate-800 flex items-center justify-between text-xs">
            <div>
              <span className="text-slate-400">Demo Login: </span>
              <span className="font-mono text-slate-200 font-semibold">demo@finsight.app</span>
              <span className="text-slate-500 mx-2">•</span>
              <span className="text-slate-400">Password: </span>
              <span className="font-mono text-slate-200 font-semibold">FinSight@2026</span>
            </div>
          </div>
        </div>
      </Card>

      {/* Intelligence Architecture Card */}
      <Card className="p-6">
        <CardHeader>
          <div className="flex items-center gap-3">
            <div className="p-2 rounded-lg bg-emerald/10 text-emerald">
              <Cpu className="w-5 h-5" />
            </div>
            <div>
              <CardTitle>Architecture & Security</CardTitle>
              <CardDescription>Production-grade technical stack specifications</CardDescription>
            </div>
          </div>
        </CardHeader>

        <div className="space-y-3 text-xs">
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <div className="p-3 bg-slate-900/80 rounded-lg border border-slate-800 space-y-1">
              <span className="font-semibold text-slate-200 flex items-center gap-1.5">
                <CheckCircle2 className="w-4 h-4 text-emerald" /> Backend Layer
              </span>
              <p className="text-slate-400">
                FastAPI 0.116 (Python 3.13) + Pydantic v2 + SQLAlchemy 2.0 ORM with PostgreSQL & SQLite dual engine.
              </p>
            </div>

            <div className="p-3 bg-slate-900/80 rounded-lg border border-slate-800 space-y-1">
              <span className="font-semibold text-slate-200 flex items-center gap-1.5">
                <CheckCircle2 className="w-4 h-4 text-emerald" /> Frontend Layer
              </span>
              <p className="text-slate-400">
                React 19 + TypeScript + Vite + Tailwind CSS + Lucide Icons + Recharts Analytics.
              </p>
            </div>

            <div className="p-3 bg-slate-900/80 rounded-lg border border-slate-800 space-y-1">
              <span className="font-semibold text-slate-200 flex items-center gap-1.5">
                <CheckCircle2 className="w-4 h-4 text-emerald" /> Security & Auth
              </span>
              <p className="text-slate-400">
                JWT HS256 tokens, Bcrypt 12-round password hashing, user-level relational data isolation.
              </p>
            </div>

            <div className="p-3 bg-slate-900/80 rounded-lg border border-slate-800 space-y-1">
              <span className="font-semibold text-slate-200 flex items-center gap-1.5">
                <CheckCircle2 className="w-4 h-4 text-emerald" /> Deterministic Engines
              </span>
              <p className="text-slate-400">
                Z-score Anomaly Detection, WMA Cash Flow Forecasting, 5-Pillar Health Scoring, Rule-Based Category Suggestions.
              </p>
            </div>
          </div>
        </div>
      </Card>

      {/* Educational Analytics Disclaimer */}
      <div className="p-4 bg-slate-900/80 border border-slate-800 rounded-xl flex items-start gap-3 text-xs text-slate-400">
        <Info className="w-4 h-4 text-primary shrink-0 mt-0.5" />
        <div>
          <span className="font-semibold text-slate-300">Disclaimer: </span>
          FinSight provides educational analytics and deterministic financial modeling. It is not intended as certified investment, tax, or professional financial advice.
        </div>
      </div>
    </div>
  );
};
