import React, { useState, useEffect } from 'react';
import {
  Target, Plus, Clock, CheckCircle2,
  Edit2, Trash2
} from 'lucide-react';
import { goalsApi } from '../services/api';
import type { FinancialGoal } from '../types';
import { formatCurrency, formatDate } from '../lib/utils';
import { Card, CardHeader, CardTitle, CardDescription } from '../components/ui/Card';
import { Button } from '../components/ui/Button';
import { Badge } from '../components/ui/Badge';
import { Input } from '../components/ui/Input';
import { Select } from '../components/ui/Select';
import { Modal } from '../components/ui/Modal';
import { Spinner } from '../components/ui/Spinner';
import { EmptyState } from '../components/ui/EmptyState';
import { ErrorBanner } from '../components/ui/ErrorBanner';

const CATEGORIES = ['Savings', 'Technology', 'Travel', 'Housing', 'Vehicle', 'Investment', 'Education', 'Lifestyle', 'Retirement', 'Other'];

export const GoalsPage: React.FC = () => {
  const [goals, setGoals] = useState<FinancialGoal[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // Modal state
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [editingGoal, setEditingGoal] = useState<FinancialGoal | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);

  const [formData, setFormData] = useState({
    name: '',
    target_amount: '',
    current_amount: '',
    target_date: new Date(Date.now() + 180 * 86400000).toISOString().split('T')[0],
    category: 'Savings'
  });

  const fetchGoals = async () => {
    try {
      setIsLoading(true);
      setError(null);
      const data = await goalsApi.list();
      setGoals(data);
    } catch (err: any) {
      console.error('Failed to load goals:', err);
      setError(err.message || 'Error fetching financial goals.');
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchGoals();
  }, []);

  const openAddModal = () => {
    setEditingGoal(null);
    setFormData({
      name: '',
      target_amount: '',
      current_amount: '0',
      target_date: new Date(Date.now() + 180 * 86400000).toISOString().split('T')[0],
      category: 'Savings'
    });
    setIsModalOpen(true);
  };

  const openEditModal = (g: FinancialGoal) => {
    setEditingGoal(g);
    setFormData({
      name: g.name,
      target_amount: String(g.target_amount),
      current_amount: String(g.current_amount),
      target_date: g.target_date,
      category: g.category
    });
    setIsModalOpen(true);
  };

  const handleDelete = async (id: number) => {
    if (!window.confirm('Are you sure you want to delete this financial goal?')) return;
    try {
      await goalsApi.delete(id);
      fetchGoals();
    } catch (err: any) {
      alert(err.message || 'Failed to delete goal.');
    }
  };

  const handleFormSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!formData.name || !formData.target_amount || Number(formData.target_amount) <= 0) {
      alert('Please provide a valid goal name and target amount.');
      return;
    }

    try {
      setIsSubmitting(true);
      const payload = {
        name: formData.name,
        target_amount: parseFloat(formData.target_amount),
        current_amount: parseFloat(formData.current_amount || '0'),
        target_date: formData.target_date,
        category: formData.category
      };

      if (editingGoal) {
        await goalsApi.update(editingGoal.id, payload);
      } else {
        await goalsApi.create(payload);
      }

      setIsModalOpen(false);
      fetchGoals();
    } catch (err: any) {
      alert(err.message || 'Failed to save goal.');
    } finally {
      setIsSubmitting(false);
    }
  };

  const totalTarget = goals.reduce((acc, g) => acc + g.target_amount, 0);
  const totalSaved = goals.reduce((acc, g) => acc + g.current_amount, 0);
  const totalRequiredMonthly = goals.reduce((acc, g) => acc + (g.status !== 'COMPLETED' ? g.required_monthly_contribution : 0), 0);

  if (isLoading && goals.length === 0) {
    return (
      <div className="py-20 flex flex-col items-center justify-center gap-3">
        <Spinner size="lg" />
        <p className="text-sm text-slate-400">Computing financial goal progress & monthly required pacing...</p>
      </div>
    );
  }

  return (
    <div className="space-y-8 animate-fade-in">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h2 className="text-xl font-bold tracking-tight text-white">Financial Goals</h2>
          <p className="text-xs text-slate-400">
            Set capital milestones and monitor automated required monthly contributions
          </p>
        </div>
        <Button onClick={openAddModal} size="md">
          <Plus className="w-4 h-4 mr-1.5" /> Create Goal
        </Button>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <Card className="p-5">
          <div className="flex items-center justify-between text-xs text-slate-400 mb-2">
            <span>Total Capital Target</span>
            <Target className="w-4 h-4 text-primary" />
          </div>
          <div className="text-2xl font-bold font-mono text-white">
            {formatCurrency(totalTarget)}
          </div>
          <p className="text-xs text-slate-500 mt-1">{goals.length} milestones tracked</p>
        </Card>

        <Card className="p-5">
          <div className="flex items-center justify-between text-xs text-slate-400 mb-2">
            <span>Current Capital Saved</span>
            <CheckCircle2 className="w-4 h-4 text-emerald" />
          </div>
          <div className="text-2xl font-bold font-mono text-emerald">
            {formatCurrency(totalSaved)}
          </div>
          <p className="text-xs text-slate-500 mt-1">
            {totalTarget > 0 ? ((totalSaved / totalTarget) * 100).toFixed(1) : 0}% overall progress
          </p>
        </Card>

        <Card className="p-5">
          <div className="flex items-center justify-between text-xs text-slate-400 mb-2">
            <span>Monthly Pacing Required</span>
            <Clock className="w-4 h-4 text-purple-400" />
          </div>
          <div className="text-2xl font-bold font-mono text-purple-300">
            {formatCurrency(totalRequiredMonthly)}/mo
          </div>
          <p className="text-xs text-slate-500 mt-1">Required to meet deadlines</p>
        </Card>
      </div>

      {error && <ErrorBanner message={error} onRetry={fetchGoals} />}

      {/* Goals Grid */}
      {goals.length === 0 ? (
        <EmptyState
          title="No financial goals created"
          description="Create milestones for emergency savings, tech upgrades, vacations, and house down payments."
          actionLabel="Create Goal"
          onAction={openAddModal}
        />
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {goals.map((g) => (
            <Card key={g.id} className="p-6 flex flex-col justify-between hover:border-slate-700 transition-colors">
              <div className="space-y-4">
                {/* Header */}
                <div className="flex items-start justify-between gap-2">
                  <div>
                    <Badge variant="neutral" size="sm" className="mb-1.5">
                      {g.category}
                    </Badge>
                    <h3 className="text-base font-semibold text-slate-100">{g.name}</h3>
                  </div>

                  <Badge
                    variant={
                      g.status === 'COMPLETED'
                        ? 'success'
                        : g.status === 'ON_TRACK'
                        ? 'primary'
                        : g.status === 'EXPIRED'
                        ? 'danger'
                        : 'warning'
                    }
                    size="sm"
                  >
                    {g.status.replace('_', ' ')}
                  </Badge>
                </div>

                {/* Progress Bar & Amounts */}
                <div className="space-y-2">
                  <div className="flex items-baseline justify-between">
                    <span className="text-lg font-bold font-mono text-white">
                      {formatCurrency(g.current_amount)}
                    </span>
                    <span className="text-xs text-slate-400 font-mono">
                      of {formatCurrency(g.target_amount)}
                    </span>
                  </div>

                  <div className="w-full bg-slate-800 rounded-full h-2 overflow-hidden">
                    <div
                      className={`h-full rounded-full transition-all duration-500 ${
                        g.status === 'COMPLETED'
                          ? 'bg-emerald'
                          : g.status === 'ON_TRACK'
                          ? 'bg-primary'
                          : 'bg-amber'
                      }`}
                      style={{ width: `${Math.min(100, g.progress_percentage)}%` }}
                    />
                  </div>
                  <div className="text-right text-[11px] font-mono text-slate-400">
                    {g.progress_percentage.toFixed(1)}% Completed
                  </div>
                </div>

                {/* Metrics Breakdown */}
                <div className="p-3 bg-slate-900/80 rounded-lg border border-slate-800 space-y-2 text-xs">
                  <div className="flex items-center justify-between text-slate-300">
                    <span>Remaining Needed:</span>
                    <span className="font-mono text-slate-100 font-medium">
                      {formatCurrency(g.remaining_amount)}
                    </span>
                  </div>

                  <div className="flex items-center justify-between text-slate-300">
                    <span>Target Date:</span>
                    <span className="font-mono text-slate-100">
                      {formatDate(g.target_date)} ({g.days_remaining}d left)
                    </span>
                  </div>

                  {g.status !== 'COMPLETED' && (
                    <div className="flex items-center justify-between pt-1 border-t border-slate-800 text-slate-200">
                      <span className="font-medium text-primary-light">Required Monthly:</span>
                      <span className="font-mono font-bold text-primary-light">
                        {formatCurrency(g.required_monthly_contribution)}/mo
                      </span>
                    </div>
                  )}
                </div>
              </div>

              {/* Actions Footer */}
              <div className="flex items-center justify-between pt-4 border-t border-surface-border mt-4">
                <span className="text-[10px] text-slate-500 font-mono">
                  Created {formatDate(g.created_at)}
                </span>
                <div className="flex items-center gap-1">
                  <button
                    onClick={() => openEditModal(g)}
                    className="p-1.5 rounded-lg text-slate-400 hover:text-slate-100 hover:bg-slate-800 transition-colors"
                  >
                    <Edit2 className="w-3.5 h-3.5" />
                  </button>
                  <button
                    onClick={() => handleDelete(g.id)}
                    className="p-1.5 rounded-lg text-slate-400 hover:text-rose hover:bg-rose/10 transition-colors"
                  >
                    <Trash2 className="w-3.5 h-3.5" />
                  </button>
                </div>
              </div>
            </Card>
          ))}
        </div>
      )}

      {/* Add / Edit Goal Modal */}
      <Modal
        isOpen={isModalOpen}
        onClose={() => setIsModalOpen(false)}
        title={editingGoal ? 'Edit Financial Goal' : 'Create Financial Goal'}
        description="Specify target corpus, savings deadline, and current progress."
      >
        <form onSubmit={handleFormSubmit} className="space-y-4">
          <Input
            label="Goal Name"
            placeholder="e.g. 6-Month Emergency Cushion, European Vacation"
            value={formData.name}
            onChange={(e) => setFormData({ ...formData, name: e.target.value })}
            required
          />

          <div className="grid grid-cols-2 gap-3">
            <Input
              label="Target Amount (₹)"
              type="number"
              step="0.01"
              min="1"
              placeholder="300000"
              value={formData.target_amount}
              onChange={(e) => setFormData({ ...formData, target_amount: e.target.value })}
              required
            />

            <Input
              label="Current Saved Amount (₹)"
              type="number"
              step="0.01"
              min="0"
              placeholder="50000"
              value={formData.current_amount}
              onChange={(e) => setFormData({ ...formData, current_amount: e.target.value })}
            />
          </div>

          <div className="grid grid-cols-2 gap-3">
            <Input
              label="Target Completion Date"
              type="date"
              value={formData.target_date}
              onChange={(e) => setFormData({ ...formData, target_date: e.target.value })}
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
              {editingGoal ? 'Update Goal' : 'Save Goal'}
            </Button>
          </div>
        </form>
      </Modal>
    </div>
  );
};
