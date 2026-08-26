import React, { useState, useEffect } from 'react';
import {
  Plus, Edit2, Trash2, Info
} from 'lucide-react';
import {
  ResponsiveContainer, PieChart, Pie, Cell, Tooltip
} from 'recharts';

import { investmentsApi } from '../services/api';
import type { PortfolioSummary, Investment } from '../types';
import { formatCurrency } from '../lib/utils';
import { Card, CardHeader, CardTitle, CardDescription } from '../components/ui/Card';
import { Button } from '../components/ui/Button';
import { Badge } from '../components/ui/Badge';
import { Input } from '../components/ui/Input';
import { Select } from '../components/ui/Select';
import { Modal } from '../components/ui/Modal';
import { Spinner } from '../components/ui/Spinner';
import { EmptyState } from '../components/ui/EmptyState';
import { ErrorBanner } from '../components/ui/ErrorBanner';

const ASSET_COLORS: Record<string, string> = {
  STOCK: '#3B82F6',
  ETF: '#10B981',
  MUTUAL_FUND: '#8B5CF6',
  CRYPTO: '#F59E0B',
  OTHER: '#64748B'
};

const ASSET_TYPES = ['STOCK', 'ETF', 'MUTUAL_FUND', 'CRYPTO', 'OTHER'];

export const InvestmentsPage: React.FC = () => {
  const [portfolio, setPortfolio] = useState<PortfolioSummary | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // Modal State
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [editingInv, setEditingInv] = useState<Investment | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);

  const [formData, setFormData] = useState({
    asset_name: '',
    symbol: '',
    asset_type: 'STOCK',
    quantity: '',
    average_buy_price: '',
    current_price: ''
  });

  const fetchPortfolio = async () => {
    try {
      setIsLoading(true);
      setError(null);
      const data = await investmentsApi.getPortfolio();
      setPortfolio(data);
    } catch (err: any) {
      console.error('Failed to load investments:', err);
      setError(err.message || 'Error fetching investment holdings.');
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchPortfolio();
  }, []);

  const openAddModal = () => {
    setEditingInv(null);
    setFormData({
      asset_name: '',
      symbol: '',
      asset_type: 'STOCK',
      quantity: '',
      average_buy_price: '',
      current_price: ''
    });
    setIsModalOpen(true);
  };

  const openEditModal = (inv: Investment) => {
    setEditingInv(inv);
    setFormData({
      asset_name: inv.asset_name,
      symbol: inv.symbol,
      asset_type: inv.asset_type,
      quantity: String(inv.quantity),
      average_buy_price: String(inv.average_buy_price),
      current_price: String(inv.current_price)
    });
    setIsModalOpen(true);
  };

  const handleDelete = async (id: number) => {
    if (!window.confirm('Are you sure you want to remove this holding?')) return;
    try {
      await investmentsApi.delete(id);
      fetchPortfolio();
    } catch (err: any) {
      alert(err.message || 'Failed to delete holding.');
    }
  };

  const handleFormSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!formData.asset_name || !formData.symbol || Number(formData.quantity) <= 0 || Number(formData.average_buy_price) <= 0) {
      alert('Please fill in all required holding fields.');
      return;
    }

    try {
      setIsSubmitting(true);
      const payload = {
        asset_name: formData.asset_name,
        symbol: formData.symbol.toUpperCase(),
        asset_type: formData.asset_type as 'STOCK' | 'ETF' | 'MUTUAL_FUND' | 'CRYPTO' | 'OTHER',
        quantity: parseFloat(formData.quantity),
        average_buy_price: parseFloat(formData.average_buy_price),
        current_price: parseFloat(formData.current_price || formData.average_buy_price)
      };

      if (editingInv) {
        await investmentsApi.update(editingInv.id, payload);
      } else {
        await investmentsApi.create(payload);
      }

      setIsModalOpen(false);
      fetchPortfolio();
    } catch (err: any) {
      alert(err.message || 'Failed to save holding.');
    } finally {
      setIsSubmitting(false);
    }
  };

  if (isLoading && !portfolio) {
    return (
      <div className="py-20 flex flex-col items-center justify-center gap-3">
        <Spinner size="lg" />
        <p className="text-sm text-slate-400">Valuating investment portfolio and asset allocation weights...</p>
      </div>
    );
  }

  return (
    <div className="space-y-8 animate-fade-in">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h2 className="text-xl font-bold tracking-tight text-white">Investment Portfolio</h2>
          <p className="text-xs text-slate-400">
            Monitor asset valuation, capital returns, and portfolio diversification
          </p>
        </div>
        <Button onClick={openAddModal} size="md">
          <Plus className="w-4 h-4 mr-1.5" /> Add Asset Holding
        </Button>
      </div>

      {/* Benchmark Disclaimer Notice */}
      <div className="p-3 bg-blue-950/30 border border-blue-800/40 rounded-xl flex items-center gap-2.5 text-xs text-blue-300">
        <Info className="w-4 h-4 text-blue-400 shrink-0" />
        <span>
          <strong>Benchmark Mode</strong>: {portfolio?.disclaimer}
        </span>
      </div>

      {/* KPI Cards */}
      {portfolio && (
        <div className="grid grid-cols-1 sm:grid-cols-4 gap-4">
          <Card className="p-5">
            <div className="text-xs text-slate-400 mb-1 font-medium">Portfolio Current Value</div>
            <div className="text-2xl font-bold font-mono text-white">
              {formatCurrency(portfolio.total_current_value)}
            </div>
            <p className="text-xs text-slate-500 mt-1">{portfolio.holdings_count} asset holdings</p>
          </Card>

          <Card className="p-5">
            <div className="text-xs text-slate-400 mb-1 font-medium">Total Invested Capital</div>
            <div className="text-2xl font-bold font-mono text-slate-300">
              {formatCurrency(portfolio.total_invested_value)}
            </div>
            <p className="text-xs text-slate-500 mt-1">Cost basis</p>
          </Card>

          <Card className="p-5">
            <div className="text-xs text-slate-400 mb-1 font-medium">Total Unrealized P&L</div>
            <div className={`text-2xl font-bold font-mono ${portfolio.total_profit_loss >= 0 ? 'text-emerald' : 'text-rose'}`}>
              {portfolio.total_profit_loss >= 0 ? '+' : ''}{formatCurrency(portfolio.total_profit_loss)}
            </div>
            <p className="text-xs text-slate-500 mt-1">Net profit/loss</p>
          </Card>

          <Card className="p-5">
            <div className="text-xs text-slate-400 mb-1 font-medium">Total Return Rate</div>
            <div className={`text-2xl font-bold font-mono ${portfolio.total_return_percentage >= 0 ? 'text-emerald' : 'text-rose'}`}>
              {portfolio.total_return_percentage >= 0 ? '+' : ''}{portfolio.total_return_percentage.toFixed(2)}%
            </div>
            <p className="text-xs text-slate-500 mt-1">Overall ROI</p>
          </Card>
        </div>
      )}

      {/* Asset Allocation & Holdings Table */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Allocation Pie Chart */}
        {portfolio && portfolio.asset_allocation.length > 0 && (
          <Card className="p-6 flex flex-col justify-between">
            <div>
              <CardHeader>
                <div>
                  <CardTitle>Asset Allocation</CardTitle>
                  <CardDescription>Capital distribution by asset class</CardDescription>
                </div>
              </CardHeader>

              <div className="h-[200px] w-full relative flex items-center justify-center my-2">
                <ResponsiveContainer width="100%" height="100%">
                  <PieChart>
                    <Pie
                      data={portfolio.asset_allocation}
                      dataKey="total_current_value"
                      nameKey="asset_type"
                      cx="50%"
                      cy="50%"
                      innerRadius={50}
                      outerRadius={75}
                      paddingAngle={3}
                    >
                      {portfolio.asset_allocation.map((entry) => (
                        <Cell
                          key={`cell-${entry.asset_type}`}
                          fill={ASSET_COLORS[entry.asset_type] || '#64748B'}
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
                      formatter={(val: any) => [formatCurrency(Number(val)), '']}
                    />
                  </PieChart>
                </ResponsiveContainer>
              </div>

              <div className="space-y-2 mt-4">
                {portfolio.asset_allocation.map((al) => (
                  <div key={al.asset_type} className="flex items-center justify-between text-xs">
                    <div className="flex items-center gap-2">
                      <span className="w-2.5 h-2.5 rounded-full" style={{ backgroundColor: ASSET_COLORS[al.asset_type] || '#64748B' }} />
                      <span className="text-slate-300 font-medium">{al.asset_type.replace('_', ' ')}</span>
                    </div>
                    <span className="font-mono text-slate-200">
                      {formatCurrency(al.total_current_value)} ({al.percentage}%)
                    </span>
                  </div>
                ))}
              </div>
            </div>
          </Card>
        )}

        {/* Holdings Table */}
        <Card className={`p-0 overflow-hidden border-surface-border ${portfolio && portfolio.asset_allocation.length > 0 ? 'lg:col-span-2' : 'lg:col-span-3'}`}>
          <div className="p-4 border-b border-surface-border">
            <h3 className="text-sm font-semibold text-slate-200">Portfolio Holdings</h3>
          </div>

          {error && <ErrorBanner message={error} onRetry={fetchPortfolio} />}

          {!portfolio || portfolio.holdings.length === 0 ? (
            <div className="p-8">
              <EmptyState
                title="No investment holdings recorded"
                description="Add stocks, ETFs, mutual funds, or crypto assets to track unrealized gains and capital allocation."
                actionLabel="Add Asset"
                onAction={openAddModal}
              />
            </div>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-left text-sm text-slate-300">
                <thead className="bg-slate-900/80 text-xs font-semibold text-slate-400 border-b border-surface-border select-none">
                  <tr>
                    <th className="py-3 px-4">Asset</th>
                    <th className="py-3 px-4">Type</th>
                    <th className="py-3 px-4 text-right">Quantity</th>
                    <th className="py-3 px-4 text-right">Avg Price</th>
                    <th className="py-3 px-4 text-right">Current Price</th>
                    <th className="py-3 px-4 text-right">Current Value</th>
                    <th className="py-3 px-4 text-right">P&L (%)</th>
                    <th className="py-3 px-4 text-right">Actions</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-surface-border/60">
                  {portfolio.holdings.map((inv) => (
                    <tr key={inv.id} className="hover:bg-slate-800/40 transition-colors">
                      <td className="py-3.5 px-4">
                        <div className="font-medium text-slate-100">{inv.asset_name}</div>
                        <div className="text-xs font-mono text-slate-400">{inv.symbol}</div>
                      </td>
                      <td className="py-3.5 px-4">
                        <Badge variant="neutral" size="sm">
                          {inv.asset_type.replace('_', ' ')}
                        </Badge>
                      </td>
                      <td className="py-3.5 px-4 text-right font-mono text-xs text-slate-200">
                        {inv.quantity}
                      </td>
                      <td className="py-3.5 px-4 text-right font-mono text-xs text-slate-400">
                        {formatCurrency(inv.average_buy_price)}
                      </td>
                      <td className="py-3.5 px-4 text-right font-mono text-xs text-slate-200">
                        {formatCurrency(inv.current_price)}
                      </td>
                      <td className="py-3.5 px-4 text-right font-mono font-semibold text-slate-100">
                        {formatCurrency(inv.current_value)}
                      </td>
                      <td className="py-3.5 px-4 text-right font-mono text-xs whitespace-nowrap">
                        <span className={`font-semibold ${inv.profit_loss >= 0 ? 'text-emerald' : 'text-rose'}`}>
                          {inv.profit_loss >= 0 ? '+' : ''}{formatCurrency(inv.profit_loss)}
                        </span>
                        <div className={`text-[10px] ${inv.return_percentage >= 0 ? 'text-emerald' : 'text-rose'}`}>
                          {inv.return_percentage >= 0 ? '+' : ''}{inv.return_percentage.toFixed(1)}%
                        </div>
                      </td>
                      <td className="py-3.5 px-4 text-right whitespace-nowrap">
                        <div className="flex items-center justify-end gap-1">
                          <button
                            onClick={() => openEditModal(inv)}
                            className="p-1.5 rounded-lg text-slate-400 hover:text-slate-100 hover:bg-slate-800 transition-colors"
                          >
                            <Edit2 className="w-3.5 h-3.5" />
                          </button>
                          <button
                            onClick={() => handleDelete(inv.id)}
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
      </div>

      {/* Add / Edit Holding Modal */}
      <Modal
        isOpen={isModalOpen}
        onClose={() => setIsModalOpen(false)}
        title={editingInv ? 'Edit Asset Holding' : 'Add Asset Holding'}
        description="Record asset holding quantities and purchase price basis."
      >
        <form onSubmit={handleFormSubmit} className="space-y-4">
          <Input
            label="Asset Name"
            placeholder="e.g. Reliance Industries, Nifty 50 ETF, Bitcoin"
            value={formData.asset_name}
            onChange={(e) => setFormData({ ...formData, asset_name: e.target.value })}
            required
          />

          <div className="grid grid-cols-2 gap-3">
            <Input
              label="Symbol / Ticker"
              placeholder="e.g. RELIANCE, NIFTYBEES, BTC"
              value={formData.symbol}
              onChange={(e) => setFormData({ ...formData, symbol: e.target.value })}
              required
            />

            <Select
              label="Asset Type"
              value={formData.asset_type}
              onChange={(e) => setFormData({ ...formData, asset_type: e.target.value })}
            >
              {ASSET_TYPES.map((t) => (
                <option key={t} value={t}>
                  {t.replace('_', ' ')}
                </option>
              ))}
            </Select>
          </div>

          <div className="grid grid-cols-3 gap-3">
            <Input
              label="Quantity"
              type="number"
              step="any"
              min="0.0001"
              placeholder="50"
              value={formData.quantity}
              onChange={(e) => setFormData({ ...formData, quantity: e.target.value })}
              required
            />

            <Input
              label="Avg Buy Price (₹)"
              type="number"
              step="0.01"
              min="0.01"
              placeholder="1500.00"
              value={formData.average_buy_price}
              onChange={(e) => setFormData({ ...formData, average_buy_price: e.target.value })}
              required
            />

            <Input
              label="Market Price (₹)"
              type="number"
              step="0.01"
              min="0.01"
              placeholder="1800.00"
              value={formData.current_price}
              onChange={(e) => setFormData({ ...formData, current_price: e.target.value })}
            />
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
              {editingInv ? 'Update Holding' : 'Save Holding'}
            </Button>
          </div>
        </form>
      </Modal>
    </div>
  );
};
