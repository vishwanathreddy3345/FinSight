import React from 'react';
import { cn } from '../../lib/utils';

export interface SelectProps extends React.SelectHTMLAttributes<HTMLSelectElement> {
  label?: string;
  error?: string;
}

export const Select = React.forwardRef<HTMLSelectElement, SelectProps>(
  ({ className, label, error, children, ...props }, ref) => {
    return (
      <div className="w-full space-y-1.5">
        {label && (
          <label className="block text-xs font-medium text-slate-300">
            {label}
          </label>
        )}
        <select
          ref={ref}
          className={cn(
            'w-full bg-slate-900/90 border border-slate-700 rounded-lg px-3 py-2 text-sm text-slate-100 placeholder-slate-500 transition-colors',
            'focus:outline-none focus:border-primary focus:ring-1 focus:ring-primary',
            error && 'border-rose focus:border-rose focus:ring-rose',
            className
          )}
          {...props}
        >
          {children}
        </select>
        {error && <p className="text-xs text-rose mt-1">{error}</p>}
      </div>
    );
  }
);
Select.displayName = 'Select';
