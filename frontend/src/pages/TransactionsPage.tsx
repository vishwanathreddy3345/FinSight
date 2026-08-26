import React, { useState, useEffect, useCallback } from 'react';
import {
  Plus, Search, Trash2, Edit2, Sparkles,
  ChevronLeft, ChevronRight
} from 'lucide-react';
import { transactionsApi } from '../services/api';
import type { Transaction } from '../types';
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

const CATEGORIES = [
  'All', 'Income', 'Housing', 'Food', 'Transport', 'Utilities',
  'Shopping', 'Entertainment', 'Healthcare', 'Education', 'Other'
];

const PAYMENT_METHODS = ['All', 'UPI', 'Credit Card', 'Debit Card', 'Net Banking', 'Cash'];

export const TransactionsPage: React.FC = () => {
  const [transactions, setTransactions] = useState<Transaction[]>([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);
  const [pageSize, setPageSize] = useState(15);

  // Filters
  const [search, setSearch] = useState('');
  const [category, setCategory] = useState('All');
  const [type, setType] = useState('All');
  const [paymentMethod, setPaymentMethod] = useState('All');
  const [sortBy, setSortBy] = useState('date');
  const [sortOrder, setSortOrder] = useState('desc');

  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // Modal State
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [editingTxn, setEditingTxn] = useState<Transaction | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);

  // Form Fields
  const [formData, setFormData] = useState({
    date: new Date().toISOString().split('T')[0],
    description: '',
    merchant: '',
    amount: '',
    type: 'EXPENSE',
    category: 'Food',
    payment_method: 'Credit Card',
    notes: ''
  });
  const [suggestedCategory, setSuggestedCategory] = useState<string | null>(null);

  const fetchTransactions = useCallback(async () => {
    try {
      setIsLoading(true);
      setError(null);

      const params: Record<string, any> = {
        page,
        page_size: pageSize,
        sort_by: sortBy,
        sort_order: sortOrder
      };
      if (search.trim()) params.search = search.trim();
      if (category !== 'All') params.category = category;
      if (type !== 'All') params.type = type;
      if (paymentMethod !== 'All') params.payment_method = paymentMethod;

      const res = await transactionsApi.list(params);
      setTransactions(res.items);
      setTotal(res.total);
      setTotalPages(res.total_pages);
    } catch (err: any) {
      console.error('Failed to load transactions:', err);
      setError(err.message || 'Error fetching transactions.');
    } finally {
      setIsLoading(false);
    }
  }, [page, pageSize, search, category, type, paymentMethod, sortBy, sortOrder]);

  useEffect(() => {
    fetchTransactions();
  }, [fetchTransactions]);

  // Handle Merchant Auto-Category Suggestion
  const handleMerchantChange = async (merchantValue: string) => {
    setFormData((prev) => ({ ...prev, merchant: merchantValue }));
    if (merchantValue.trim().length >= 3 && formData.type === 'EXPENSE') {
      try {
        const suggestion = await transactionsApi.suggestCategory(merchantValue, formData.description);
        if (suggestion.category && suggestion.category !== 'Other') {
          setSuggestedCategory(suggestion.category);
          setFormData((prev) => ({ ...prev, category: suggestion.category }));
        }
      } catch {
        // Ignore suggestion failures silently
      }
    }
  };

  const openAddModal = () => {
    setEditingTxn(null);
    setFormData({
      date: new Date().toISOString().split('T')[0],
      description: '',
      merchant: '',
      amount: '',
      type: 'EXPENSE',
      category: 'Food',
      payment_method: 'Credit Card',
      notes: ''
    });
    setSuggestedCategory(null);
    setIsModalOpen(true);
  };

  const openEditModal = (txn: Transaction) => {
    setEditingTxn(txn);
    setFormData({
      date: txn.date,
      description: txn.description,
      merchant: txn.merchant,
      amount: String(txn.amount),
      type: txn.type,
      category: txn.category,
      payment_method: txn.payment_method,
      notes: txn.notes || ''
    });
    setSuggestedCategory(null);
    setIsModalOpen(true);
  };

  const handleDelete = async (id: number) => {
    if (!window.confirm('Are you sure you want to delete this transaction record?')) return;
    try {
      await transactionsApi.delete(id);
      fetchTransactions();
    } catch (err: any) {
      alert(err.message || 'Failed to delete transaction.');
    }
  };

  const handleFormSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!formData.merchant || !formData.amount || Number(formData.amount) <= 0) {
      alert('Please provide a valid merchant name and positive amount.');
      return;
    }

    try {
      setIsSubmitting(true);
      const payload = {
        date: formData.date,
        description: formData.description || formData.merchant,
        merchant: formData.merchant,
        amount: parseFloat(formData.amount),
        type: formData.type as 'INCOME' | 'EXPENSE',
        category: formData.category,
        payment_method: formData.payment_method,
        notes: formData.notes || undefined
      };

      if (editingTxn) {
        await transactionsApi.update(editingTxn.id, payload);
      } else {
        await transactionsApi.create(payload);
      }

      setIsModalOpen(false);
      fetchTransactions();
    } catch (err: any) {
      alert(err.message || 'Failed to save transaction.');
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div className="space-y-6 animate-fade-in">
      {/* Header Actions */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h2 className="text-xl font-bold tracking-tight text-white">Transaction Management</h2>
          <p className="text-xs text-slate-400">
            {total.toLocaleString()} database-backed financial transactions
          </p>
        </div>
        <div className="flex items-center gap-3">
          <Button onClick={openAddModal} size="md" className="shrink-0">
            <Plus className="w-4 h-4 mr-1.5" /> Add Transaction
          </Button>
        </div>
      </div>

      {/* Filter and Search Bar */}
      <Card className="p-4 space-y-3">
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-3">
          {/* Search Input */}
          <div className="lg:col-span-2">
            <Input
              placeholder="Search description, merchant, or notes..."
              value={search}
              onChange={(e) => {
                setSearch(e.target.value);
                setPage(1);
              }}
              icon={<Search className="w-4 h-4" />}
            />
          </div>

          {/* Category Filter */}
          <div>
            <Select
              value={category}
              onChange={(e) => {
                setCategory(e.target.value);
                setPage(1);
              }}
            >
              {CATEGORIES.map((c) => (
                <option key={c} value={c}>
                  Category: {c}
                </option>
              ))}
            </Select>
          </div>

          {/* Type Filter */}
          <div>
            <Select
              value={type}
              onChange={(e) => {
                setType(e.target.value);
                setPage(1);
              }}
            >
              <option value="All">Type: All</option>
              <option value="EXPENSE">Expense Only</option>
              <option value="INCOME">Income Only</option>
            </Select>
          </div>

          {/* Payment Method Filter */}
          <div>
            <Select
              value={paymentMethod}
              onChange={(e) => {
                setPaymentMethod(e.target.value);
                setPage(1);
              }}
            >
              {PAYMENT_METHODS.map((pm) => (
                <option key={pm} value={pm}>
                  Method: {pm}
                </option>
              ))}
            </Select>
          </div>
        </div>
      </Card>

      {/* Error Message */}
      {error && <ErrorBanner message={error} onRetry={fetchTransactions} />}

      {/* Transactions Table Card */}
      <Card className="p-0 overflow-hidden border-surface-border">
        {isLoading ? (
          <div className="py-16">
            <Spinner size="md" />
          </div>
        ) : transactions.length === 0 ? (
          <div className="p-8">
            <EmptyState
              title="No transactions found"
              description="No transactions match your current search or filter criteria. Try clearing filters or adding a new transaction."
              actionLabel="Add Transaction"
              onAction={openAddModal}
            />
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm text-slate-300">
              <thead className="bg-slate-900/80 text-xs font-semibold text-slate-400 border-b border-surface-border select-none">
                <tr>
                  <th className="py-3 px-4">Date</th>
                  <th className="py-3 px-4">Merchant & Description</th>
                  <th className="py-3 px-4">Category</th>
                  <th className="py-3 px-4">Payment Method</th>
                  <th className="py-3 px-4 text-right">Amount</th>
                  <th className="py-3 px-4 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-surface-border/60">
                {transactions.map((txn) => (
                  <tr key={txn.id} className="hover:bg-slate-800/40 transition-colors">
                    {/* Date */}
                    <td className="py-3.5 px-4 font-mono text-xs text-slate-400 whitespace-nowrap">
                      {formatDate(txn.date)}
                    </td>

                    {/* Merchant & Description */}
                    <td className="py-3.5 px-4">
                      <div className="font-medium text-slate-100">{txn.merchant}</div>
                      <div className="text-xs text-slate-400 truncate max-w-xs">{txn.description}</div>
                    </td>

                    {/* Category */}
                    <td className="py-3.5 px-4">
                      <Badge variant={txn.type === 'INCOME' ? 'success' : 'neutral'} size="sm">
                        {txn.category}
                      </Badge>
                    </td>

                    {/* Payment Method */}
                    <td className="py-3.5 px-4 text-xs text-slate-400 whitespace-nowrap">
                      {txn.payment_method}
                    </td>

                    {/* Amount */}
                    <td className="py-3.5 px-4 text-right font-mono font-semibold whitespace-nowrap">
                      <span className={txn.type === 'INCOME' ? 'text-emerald' : 'text-slate-100'}>
                        {txn.type === 'INCOME' ? '+' : '-'}
                        {formatCurrency(txn.amount)}
                      </span>
                    </td>

                    {/* Actions */}
                    <td className="py-3.5 px-4 text-right whitespace-nowrap">
                      <div className="flex items-center justify-end gap-1">
                        <button
                          onClick={() => openEditModal(txn)}
                          className="p-1.5 rounded-lg text-slate-400 hover:text-slate-100 hover:bg-slate-800 transition-colors"
                          title="Edit"
                        >
                          <Edit2 className="w-3.5 h-3.5" />
                        </button>
                        <button
                          onClick={() => handleDelete(txn.id)}
                          className="p-1.5 rounded-lg text-slate-400 hover:text-rose hover:bg-rose/10 transition-colors"
                          title="Delete"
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

        {/* Pagination Controls */}
        <div className="flex items-center justify-between px-6 py-4 border-t border-surface-border text-xs text-slate-400">
          <div>
            Showing <span className="text-slate-200 font-medium">{Math.min(total, (page - 1) * pageSize + 1)}</span> to{' '}
            <span className="text-slate-200 font-medium">{Math.min(total, page * pageSize)}</span> of{' '}
            <span className="text-slate-200 font-medium">{total.toLocaleString()}</span> entries
          </div>

          <div className="flex items-center gap-2">
            <Button
              size="sm"
              variant="outline"
              disabled={page <= 1}
              onClick={() => setPage((p) => Math.max(1, p - 1))}
            >
              <ChevronLeft className="w-3.5 h-3.5" /> Previous
            </Button>
            <span className="px-2 font-mono">
              Page {page} / {totalPages}
            </span>
            <Button
              size="sm"
              variant="outline"
              disabled={page >= totalPages}
              onClick={() => setPage((p) => Math.min(totalPages, p + 1))}
            >
              Next <ChevronRight className="w-3.5 h-3.5" />
            </Button>
          </div>
        </div>
      </Card>

      {/* Add / Edit Transaction Modal */}
      <Modal
        isOpen={isModalOpen}
        onClose={() => setIsModalOpen(false)}
        title={editingTxn ? 'Edit Transaction' : 'Record New Transaction'}
        description="Enter transaction details below. FinSight will auto-suggest the category."
      >
        <form onSubmit={handleFormSubmit} className="space-y-4">
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium text-slate-300 mb-1.5">Transaction Type</label>
              <div className="grid grid-cols-2 gap-2">
                <button
                  type="button"
                  onClick={() => setFormData({ ...formData, type: 'EXPENSE' })}
                  className={`py-2 rounded-lg text-xs font-semibold transition-colors border ${
                    formData.type === 'EXPENSE'
                      ? 'bg-rose/15 text-rose border-rose/40'
                      : 'bg-slate-900 border-slate-700 text-slate-400'
                  }`}
                >
                  Expense
                </button>
                <button
                  type="button"
                  onClick={() => setFormData({ ...formData, type: 'INCOME', category: 'Income' })}
                  className={`py-2 rounded-lg text-xs font-semibold transition-colors border ${
                    formData.type === 'INCOME'
                      ? 'bg-emerald/15 text-emerald border-emerald/40'
                      : 'bg-slate-900 border-slate-700 text-slate-400'
                  }`}
                >
                  Income
                </button>
              </div>
            </div>

            <Input
              label="Transaction Date"
              type="date"
              value={formData.date}
              onChange={(e) => setFormData({ ...formData, date: e.target.value })}
              required
            />
          </div>

          <div className="grid grid-cols-2 gap-3">
            <Input
              label="Merchant / Entity"
              placeholder="e.g. Swiggy, Uber, Amazon, Netflix"
              value={formData.merchant}
              onChange={(e) => handleMerchantChange(e.target.value)}
              required
            />

            <Input
              label="Amount (₹)"
              type="number"
              step="0.01"
              min="0.01"
              placeholder="1250.00"
              value={formData.amount}
              onChange={(e) => setFormData({ ...formData, amount: e.target.value })}
              required
            />
          </div>

          {/* Auto Category Suggestion Indicator */}
          {suggestedCategory && formData.type === 'EXPENSE' && (
            <div className="flex items-center gap-2 p-2.5 rounded-lg bg-primary/10 border border-primary/30 text-xs text-primary-light">
              <Sparkles className="w-4 h-4 text-primary shrink-0" />
              <span>
                Auto-suggested <strong>{suggestedCategory}</strong> based on merchant keyword rule. You can override below.
              </span>
            </div>
          )}

          <div className="grid grid-cols-2 gap-3">
            <Select
              label="Category"
              value={formData.category}
              onChange={(e) => setFormData({ ...formData, category: e.target.value })}
            >
              {CATEGORIES.filter((c) => c !== 'All').map((c) => (
                <option key={c} value={c}>
                  {c}
                </option>
              ))}
            </Select>

            <Select
              label="Payment Method"
              value={formData.payment_method}
              onChange={(e) => setFormData({ ...formData, payment_method: e.target.value })}
            >
              {PAYMENT_METHODS.filter((pm) => pm !== 'All').map((pm) => (
                <option key={pm} value={pm}>
                  {pm}
                </option>
              ))}
            </Select>
          </div>

          <Input
            label="Description / Purpose (Optional)"
            placeholder="e.g. Dinner with team after product launch"
            value={formData.description}
            onChange={(e) => setFormData({ ...formData, description: e.target.value })}
          />

          <Input
            label="Notes (Optional)"
            placeholder="Additional tags or split notes..."
            value={formData.notes}
            onChange={(e) => setFormData({ ...formData, notes: e.target.value })}
          />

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
              {editingTxn ? 'Update Transaction' : 'Save Transaction'}
            </Button>
          </div>
        </form>
      </Modal>
    </div>
  );
};
