import React from 'react';
import { NavLink } from 'react-router-dom';
import {
  LayoutDashboard,
  ArrowLeftRight,
  BarChart3,
  CalendarDays,
  Target,
  TrendingUp,
  LineChart,
  Lightbulb,
  Bot,
  Settings,
  Sparkles
} from 'lucide-react';
import { cn } from '../../lib/utils';

interface SidebarNavProps {
  onItemClick?: () => void;
}

export const NAV_ITEMS = [
  { name: 'Dashboard', path: '/', icon: LayoutDashboard },
  { name: 'Transactions', path: '/transactions', icon: ArrowLeftRight },
  { name: 'Analytics', path: '/analytics', icon: BarChart3 },
  { name: 'Subscriptions', path: '/subscriptions', icon: CalendarDays },
  { name: 'Goals', path: '/goals', icon: Target },
  { name: 'Investments', path: '/investments', icon: TrendingUp },
  { name: 'Forecast', path: '/forecast', icon: LineChart },
  { name: 'Insights', path: '/insights', icon: Lightbulb },
  { name: 'Copilot', path: '/copilot', icon: Bot, isSpecial: true },
  { name: 'Settings', path: '/settings', icon: Settings },
];

export const SidebarNav: React.FC<SidebarNavProps> = ({ onItemClick }) => {
  return (
    <aside className="w-64 h-full flex flex-col bg-surface border-r border-surface-border select-none">
      {/* Brand Logo */}
      <div className="h-16 flex items-center px-6 gap-3 border-b border-surface-border">
        <div className="w-8 h-8 rounded-lg bg-primary/20 border border-primary/40 flex items-center justify-center text-primary font-bold shadow-sm">
          <Sparkles className="w-4 h-4 text-primary" />
        </div>
        <div className="flex flex-col">
          <div className="flex items-center gap-1.5">
            <span className="font-bold text-base tracking-tight text-white">FINsight</span>
            <span className="text-[10px] uppercase font-bold tracking-wider px-1.5 py-0.5 rounded bg-primary/10 text-primary border border-primary/20">
              v1.0
            </span>
          </div>
          <span className="text-[10px] text-slate-400">Financial Intelligence</span>
        </div>
      </div>

      {/* Navigation Links */}
      <nav className="flex-1 px-3 py-4 space-y-1 overflow-y-auto">
        <div className="px-3 pb-2 text-[11px] font-semibold text-slate-500 uppercase tracking-wider">
          Intelligence Platform
        </div>
        {NAV_ITEMS.map((item) => {
          const Icon = item.icon;
          return (
            <NavLink
              key={item.path}
              to={item.path}
              onClick={onItemClick}
              end={item.path === '/'}
              className={({ isActive }) =>
                cn(
                  'flex items-center gap-3 px-3 py-2 rounded-lg text-sm font-medium transition-all group relative',
                  isActive
                    ? 'bg-primary/15 text-primary-light font-semibold border border-primary/30 shadow-sm'
                    : 'text-slate-400 hover:text-slate-200 hover:bg-surface-hover/60',
                  item.isSpecial && !isActive && 'text-blue-300'
                )
              }
            >
              {({ isActive }) => (
                <>
                  <Icon className={cn('w-4 h-4 transition-colors', isActive ? 'text-primary' : 'text-slate-400 group-hover:text-slate-200')} />
                  <span>{item.name}</span>
                  {item.isSpecial && (
                    <span className="ml-auto text-[10px] font-semibold bg-blue-500/20 text-blue-300 px-1.5 py-0.5 rounded-full border border-blue-500/30">
                      AI
                    </span>
                  )}
                  {isActive && (
                    <span className="absolute left-0 top-2 bottom-2 w-1 bg-primary rounded-r" />
                  )}
                </>
              )}
            </NavLink>
          );
        })}
      </nav>

      {/* Bottom Footer Status */}
      <div className="p-4 border-t border-surface-border">
        <div className="p-3 bg-surface-card rounded-lg border border-surface-border/80 flex items-center gap-2.5">
          <div className="w-2 h-2 rounded-full bg-emerald animate-pulse" />
          <div className="text-xs">
            <p className="font-medium text-slate-200">Database Active</p>
            <p className="text-[11px] text-slate-400">Deterministic Engine</p>
          </div>
        </div>
      </div>
    </aside>
  );
};
