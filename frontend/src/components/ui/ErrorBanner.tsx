import React from 'react';
import { AlertCircle, RefreshCw } from 'lucide-react';
import { Button } from './Button';

export interface ErrorBannerProps {
  message: string;
  onRetry?: () => void;
}

export const ErrorBanner: React.FC<ErrorBannerProps> = ({ message, onRetry }) => {
  return (
    <div className="flex items-center justify-between p-4 bg-rose-950/40 border border-rose-800/60 rounded-xl text-rose-200 text-sm">
      <div className="flex items-center gap-3">
        <AlertCircle className="w-5 h-5 text-rose-400 shrink-0" />
        <span>{message}</span>
      </div>
      {onRetry && (
        <Button size="sm" variant="ghost" className="text-rose-300 hover:text-white" onClick={onRetry}>
          <RefreshCw className="w-3.5 h-3.5 mr-1" /> Retry
        </Button>
      )}
    </div>
  );
};
