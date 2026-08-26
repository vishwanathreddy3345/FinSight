import React, { useState, useEffect } from 'react';
import {
  Plus, AlertTriangle, Calendar, CreditCard, CheckCircle,
  Trash2, Edit2
} from 'lucide-react';
import { subscriptionsApi } from '../services/api';
import type { Subscription, SubscriptionSummary } from '../types';
import { formatCurrency, formatDate } from '../lib/utils';
import { Card } from '../components/ui/Card';
import { Button } from '../components/ui/Button';
import { Badge } from '../components/ui/Badge';
import { Input } from '../components/ui/Input';
import { Select } from '../components/ui/Select';
import { Modal } from '../components/ui/Modal';
import { Spinner } from '../components/ui/Spinner';
import { EmptyState } from '../components/ui/EmptyState';
import { ErrorBanner } from '../components/ui/ErrorBanner';

const CATEGORIES = ['Entertainment', 'Utilities', 'Food', 'Healthcare', 'Education', 'Other'];

export const SubscriptionsPage: React.FC = () => {
  const [subscriptions, setSubscriptions] = useState<Subscription[]>([]);
  const [summary, setSummary] = useState<SubscriptionSummary | null>(null);
  const [statusFilter, setStatusFilter] = useState<string>('ALL');

  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // Modal State
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [editingSub, setEditingSub] = useState<Subscription | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);

  const [formData, setFormData] = useState({
    merchant: '',
    amount: '',
    billing_cycle: 'MONTHLY',
    next_billing_date: new Date().toISOString().split('T')[0],
    category: 'Entertainment',
    status: 'ACTIVE'
  });

  const fetchData = async () => {
    try {
      setIsLoading(true);
      setError(null);
      const [subs, sum] = await Promise.all([
        subscriptionsApi.list(statusFilter === 'ALL' ? undefined : statusFilter),
        subscriptionsApi.getSummary()
      ]);
      setSubscriptions(subs);
      setSummary(sum);
    } catch (err: any) {
      console.error('Failed to load subscriptions:', err);
      setError(err.message || 'Error fetching subscription data.');
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, [statusFilter]);

  const openAddModal = () => {
    setEditingSub(null);
    setFormData({
      merchant: '',
      amount: '',
      billing_cycle: 'MONTHLY',
      next_billing_date: new Date().toISOString().split('T')[0],
      category: 'Entertainment',
      status: 'ACTIVE'
    });
    setIsModalOpen(true);
  };

  const openEditModal = (sub: Subscription) => {
    setEditingSub(sub);
    setFormData({
      merchant: sub.merchant,
      amount: String(sub.amount),
      billing_cycle: sub.billing_cycle,
      next_billing_date: sub.next_billing_date,
      category: sub.category,
      status: sub.status
    });
    setIsModalOpen(true);
  };

  const handleDelete = async (id: number) => {
    if (!window.confirm('Are you sure you want to remove this subscription?')) return;
    try {
      await subscriptionsApi.delete(id);
      fetchData();
    } catch (err: any) {
      alert(err.message || 'Failed to delete subscription.');
    }
  };

  const handleFormSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!formData.merchant || !formData.amount || Number(formData.amount) <= 0) {
      alert('Please fill all required fields with valid values.');
      return;
    }

    try {
      setIsSubmitting(true);
      const payload = {
        merchant: formData.merchant,
        amount: parseFloat(formData.amount),
        billing_cycle: formData.billing_cycle as 'MONTHLY' | 'YEARLY' | 'WEEKLY',
        next_billing_date: formData.next_billing_date,
        category: formData.category,
        status: formData.status as 'ACTIVE' | 'PAUSED' | 'CANCELLED'
      };

      if (editingSub) {
        await subscriptionsApi.update(editingSub.id, payload);
      } else {
        await subscriptionsApi.create(payload);
      }

      setIsModalOpen(false);
      fetchData();
    } catch (err: any) {
      alert(err.message || 'Failed to save subscription.');
    } finally {
      setIsSubmitting(false);
    }
  };

  if (isLoading && !summary) {
    return (
      <div className="py-20 flex flex-col items-center justify-center gap-3">
        <Spinner size="lg" />
        <p className="text-sm text-slate-400">Scanning recurring commitments & duplicate subscriptions...</p>
      </div>
    );
  }

  return (
    <div className="space-y-8 animate-fade-in">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h2 className="text-xl font-bold tracking-tight text-white">Subscription Intelligence</h2>
          <p className="text-xs text-slate-400">
            Monitor recurring memberships, renewal schedules, and duplicate services
          </p>
        </div>
        <Button onClick={openAddModal} size="md">
          <Plus className="w-4 h-4 mr-1.5" /> Add Subscription
        </Button>
      </div>

      {/* Duplicate Detection Alert Banner */}
      {summary?.potential_duplicates && summary.potential_duplicates.length > 0 && (
        <div className="p-4 bg-amber-950/30 border border-amber-800/60 rounded-xl space-y-2 animate-fade-in">
          <div className="flex items-center gap-2 text-amber-300 font-semibold text-sm">
            <AlertTriangle className="w-5 h-5 text-amber-400 shrink-0" />
            <span>Potential Duplicate Subscription Detected</span>
          </div>
          {summary.potential_duplicates.map((dup, idx) => (
            <p key={idx} className="text-xs text-slate-300 pl-7">
              {dup.message}
            </p>
          ))}
        </div>
      )}

      {/* Summary KPI Cards */}
      {summary && (
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
          <Card className="p-5">
            <div className="flex items-center justify-between text-xs text-slate-400 mb-2">
              <span>Total Monthly Recurring</span>
              <CreditCard className="w-4 h-4 text-primary" />
            </div>
            <div className="text-2xl font-bold font-mono text-white">
              {formatCurrency(summary.total_monthly_cost)}
            </div>
            <p className="text-xs text-slate-500 mt-1">Normalized 30-day recurring outflow</p>
          </Card>

          <Card className="p-5">
            <div className="flex items-center justify-between text-xs text-slate-400 mb-2">
              <span>Annualized Recurring</span>
              <Calendar className="w-4 h-4 text-purple-400" />
            </div>
            <div className="text-2xl font-bold font-mono text-purple-300">
              {formatCurrency(summary.total_yearly_cost)}
            </div>
            <p className="text-xs text-slate-500 mt-1">Yearly recurring commitment</p>
          </Card>

          <Card className="p-5">
            <div className="flex items-center justify-between text-xs text-slate-400 mb-2">
              <span>Active Subscriptions</span>
              <CheckCircle className="w-4 h-4 text-emerald" />
            </div>
            <div className="text-2xl font-bold font-mono text-emerald">
              {summary.active_count} <span className="text-xs font-normal text-slate-400">active</span>
            </div>
            <p className="text-xs text-slate-500 mt-1">{summary.paused_count} paused</p>
          </Card>
        </div>
      )}

      {/* Subscriptions Table */}
      <Card className="p-0 overflow-hidden border-surface-border">
        <div className="p-4 border-b border-surface-border flex items-center justify-between">
          <h3 className="text-sm font-semibold text-slate-200">All Recurring Commitments</h3>

          {/* Status filter */}
          <div className="flex items-center gap-1 bg-slate-900 p-1 rounded-lg border border-slate-800 text-xs">
            {['ALL', 'ACTIVE', 'PAUSED', 'CANCELLED'].map((st) => (
              <button
                key={st}
                onClick={() => setStatusFilter(st)}
                className={`px-2.5 py-1 rounded capitalize transition-colors ${
                  statusFilter === st
                    ? 'bg-primary text-white'
                    : 'text-slate-400 hover:text-slate-200'
                }`}
              >
                {st.toLowerCase()}
              </button>
            ))}
          </div>
        </div>

        {error && <ErrorBanner message={error} onRetry={fetchData} />}

        {subscriptions.length === 0 ? (
          <div className="p-8">
            <EmptyState
              title="No subscriptions recorded"
              description="Add your recurring software, OTT, utility, and gym memberships to track monthly commitments."
              actionLabel="Add Subscription"
              onAction={openAddModal}
            />
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm text-slate-300">
              <thead className="bg-slate-900/80 text-xs font-semibold text-slate-400 border-b border-surface-border select-none">
                <tr>
                  <th className="py-3 px-4">Service & Merchant</th>
                  <th className="py-3 px-4">Category</th>
                  <th className="py-3 px-4">Billing Cycle</th>
                  <th className="py-3 px-4">Next Billing Date</th>
                  <th className="py-3 px-4">Status</th>
                  <th className="py-3 px-4 text-right">Amount</th>
                  <th className="py-3 px-4 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-surface-border/60">
                {subscriptions.map((sub) => (
                  <tr key={sub.id} className="hover:bg-slate-800/40 transition-colors">
                    <td className="py-3.5 px-4 font-medium text-slate-100">
                      {sub.merchant}
                    </td>
                    <td className="py-3.5 px-4">
                      <Badge variant="neutral" size="sm">
                        {sub.category}
                      </Badge>
                    </td>
                    <td className="py-3.5 px-4 text-xs text-slate-400 font-mono">
                      {sub.billing_cycle}
                    </td>
                    <td className="py-3.5 px-4 text-xs font-mono text-slate-300">
                      {formatDate(sub.next_billing_date)}
                    </td>
                    <td className="py-3.5 px-4">
                      <Badge
                        variant={
                          sub.status === 'ACTIVE'
                            ? 'success'
                            : sub.status === 'PAUSED'
                            ? 'warning'
                            : 'danger'
                        }
                        size="sm"
                      >
                        {sub.status}
                      </Badge>
                    </td>
                    <td className="py-3.5 px-4 text-right font-mono font-semibold text-slate-100">
                      {formatCurrency(sub.amount)}
                    </td>
                    <td className="py-3.5 px-4 text-right">
                      <div className="flex items-center justify-end gap-1">
                        <button
                          onClick={() => openEditModal(sub)}
                          className="p-1.5 rounded-lg text-slate-400 hover:text-slate-100 hover:bg-slate-800 transition-colors"
                        >
                          <Edit2 className="w-3.5 h-3.5" />
                        </button>
                        <button
                          onClick={() => handleDelete(sub.id)}
                          className="p-1.5 rounded-lg text-slate-400 hover:text-rose hover:bg-rose/10 transition-colors"
                        >
                          <Trash2 className="w-3.5 h-3.5" />
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </Card>

      {/* Add / Edit Subscription Modal */}
      <Modal
        isOpen={isModalOpen}
        onClose={() => setIsModalOpen(false)}
        title={editingSub ? 'Edit Subscription' : 'Add Recurring Subscription'}
        description="Configure subscription billing cycle and next renewal date."
      >
        <form onSubmit={handleFormSubmit} className="space-y-4">
          <Input
            label="Service / Merchant Name"
            placeholder="e.g. Netflix, Spotify, AWS Cloud"
            value={formData.merchant}
            onChange={(e) => setFormData({ ...formData, merchant: e.target.value })}
            required
          />

          <div className="grid grid-cols-2 gap-3">
            <Input
              label="Amount (₹)"
              type="number"
              step="0.01"
              min="0.01"
              placeholder="649.00"
              value={formData.amount}
              onChange={(e) => setFormData({ ...formData, amount: e.target.value })}
              required
            />

            <Select
              label="Billing Cycle"
              value={formData.billing_cycle}
              onChange={(e) => setFormData({ ...formData, billing_cycle: e.target.value })}
            >
              <option value="MONTHLY">Monthly</option>
              <option value="YEARLY">Yearly</option>
              <option value="WEEKLY">Weekly</option>
            </Select>
          </div>

          <div className="grid grid-cols-2 gap-3">
            <Input
              label="Next Billing Date"
              type="date"
              value={formData.next_billing_date}
              onChange={(e) => setFormData({ ...formData, next_billing_date: e.target.value })}
              required
            />

            <Select
              label="Category"
              value={formData.category}
              onChange={(e) => setFormData({ ...formData, category: e.target.value })}
            >
              {CATEGORIES.map((c) => (
                <option key={c} value={c}>
                  {c}
                </option>
              ))}
            </Select>
          </div>

          <Select
            label="Status"
            value={formData.status}
            onChange={(e) => setFormData({ ...formData, status: e.target.value })}
          >
            <option value="ACTIVE">Active</option>
            <option value="PAUSED">Paused</option>
            <option value="CANCELLED">Cancelled</option>
          </Select>

          <div className="flex items-center justify-end gap-3 pt-4 border-t border-surface-border">
            <Button
              type="button"
              variant="outline"
              onClick={() => setIsModalOpen(false)}
            >
              Cancel
            </Button>
            <Button
              type="submit"
              variant="primary"
              isLoading={isSubmitting}
            >
              {editingSub ? 'Update Subscription' : 'Save Subscription'}
            </Button>
          </div>
        </form>
      </Modal>
    </div>
  );
};
