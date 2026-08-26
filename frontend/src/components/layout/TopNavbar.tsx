import React, { useState } from 'react';
import { useLocation, Link, useNavigate } from 'react-router-dom';
import { Menu, Bell, LogOut } from 'lucide-react';
import { useAuth } from '../../context/AuthContext';

interface TopNavbarProps {
  onMenuToggle: () => void;
}

const PAGE_TITLES: Record<string, { title: string; subtitle: string }> = {
  '/': { title: 'Dashboard', subtitle: 'Real-time financial intelligence & KPIs' },
  '/transactions': { title: 'Transactions', subtitle: 'Search, filter, and manage financial records' },
  '/analytics': { title: 'Financial Analytics', subtitle: 'Multi-period cash flow, breakdown & trends' },
  '/subscriptions': { title: 'Subscription Intelligence', subtitle: 'Recurring commitments & duplicate alerts' },
  '/goals': { title: 'Financial Goals', subtitle: 'Target milestones and required monthly pace' },
  '/investments': { title: 'Investment Portfolio', subtitle: 'Holdings, asset allocation & benchmark valuations' },
  '/forecast': { title: 'Cash Flow Forecast', subtitle: '3 & 6-month predictive balance projections' },
  '/insights': { title: 'Actionable Insights', subtitle: 'Automated statistical triggers & spending alerts' },
  '/copilot': { title: 'Financial Copilot', subtitle: 'Deterministic NLP intelligence assistant' },
  '/settings': { title: 'System & Preferences', subtitle: 'Account details and environment status' },
};

export const TopNavbar: React.FC<TopNavbarProps> = ({ onMenuToggle }) => {
  const location = useLocation();
  const navigate = useNavigate();
  const { user, logout } = useAuth();
  const [dropdownOpen, setDropdownOpen] = useState(false);

  const currentPage = PAGE_TITLES[location.pathname] || {
    title: 'FINsight',
    subtitle: 'Financial Intelligence Platform'
  };

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  return (
    <header className="h-16 bg-surface/80 backdrop-blur-md border-b border-surface-border px-6 flex items-center justify-between sticky top-0 z-30">
      {/* Left: Mobile Toggle & Page Title */}
      <div className="flex items-center gap-4">
        <button
          onClick={onMenuToggle}
          className="lg:hidden p-2 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800 transition-colors"
          aria-label="Toggle menu"
        >
          <Menu className="w-5 h-5" />
        </button>

        <div>
          <h1 className="text-base font-semibold text-slate-100 tracking-tight leading-tight">
            {currentPage.title}
          </h1>
          <p className="text-xs text-slate-400 hidden sm:block">
            {currentPage.subtitle}
          </p>
        </div>
      </div>

      {/* Right: Actions, Notifications, User Profile */}
      <div className="flex items-center gap-3">
        {/* Quick Insights Bell */}
        <Link
          to="/insights"
          className="relative p-2 rounded-lg text-slate-400 hover:text-slate-100 hover:bg-slate-800 transition-colors"
          title="Attention & Insights"
        >
          <Bell className="w-4 h-4" />
          <span className="absolute top-1.5 right-1.5 w-2 h-2 rounded-full bg-primary ring-2 ring-surface" />
        </Link>

        {/* User Dropdown */}
        <div className="relative">
          <button
            onClick={() => setDropdownOpen(!dropdownOpen)}
            className="flex items-center gap-2.5 p-1.5 pr-3 rounded-lg hover:bg-slate-800 transition-colors border border-transparent hover:border-surface-border"
          >
            <div className="w-7 h-7 rounded-full bg-primary/20 border border-primary/40 flex items-center justify-center text-primary text-xs font-semibold">
              {user?.name ? user.name.charAt(0).toUpperCase() : 'U'}
            </div>
            <div className="text-left hidden md:block">
              <p className="text-xs font-medium text-slate-200 leading-none truncate max-w-[120px]">
                {user?.name || 'User'}
              </p>
              <p className="text-[10px] text-slate-400 leading-none mt-1">
                {user?.email || 'demo@finsight.app'}
              </p>
            </div>
          </button>

          {/* Profile Dropdown Menu */}
          {dropdownOpen && (
            <>
              <div
                className="fixed inset-0 z-40"
                onClick={() => setDropdownOpen(false)}
              />
              <div className="absolute right-0 mt-2 w-56 bg-surface-card border border-surface-border rounded-xl shadow-xl z-50 py-2 animate-fade-in">
                <div className="px-4 py-2 border-b border-surface-border/60">
                  <p className="text-xs font-medium text-slate-200">{user?.name}</p>
                  <p className="text-[11px] text-slate-400 truncate">{user?.email}</p>
                  <span className="inline-block text-[10px] uppercase font-bold mt-1 px-1.5 py-0.5 rounded bg-primary/10 text-primary border border-primary/20">
                    {user?.role || 'USER'}
                  </span>
                </div>

                <Link
                  to="/settings"
                  onClick={() => setDropdownOpen(false)}
                  className="flex items-center gap-2 px-4 py-2 text-xs text-slate-300 hover:bg-slate-800 hover:text-white transition-colors"
                >
                  System & Preferences
                </Link>

                <div className="border-t border-surface-border/60 mt-1 pt-1">
                  <button
                    onClick={handleLogout}
                    className="w-full flex items-center gap-2 px-4 py-2 text-xs text-rose hover:bg-rose/10 transition-colors"
                  >
                    <LogOut className="w-3.5 h-3.5" />
                    Sign Out
                  </button>
                </div>
              </div>
            </>
          )}
        </div>
      </div>
    </header>
  );
};
