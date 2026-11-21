import React from 'react';

interface StatusBadgeProps {
  status: string;
  variant?: 'nominal' | 'warning' | 'critical' | 'neutral' | 'active';
  pulse?: boolean;
  className?: string;
}

export const StatusBadge: React.FC<StatusBadgeProps> = ({
  status,
  variant = 'nominal',
  pulse = false,
  className = '',
}) => {
  const getColors = () => {
    switch (variant) {
      case 'critical':
        return 'bg-primary-container/20 border-primary-container text-primary shadow-[0_0_8px_rgba(227,38,54,0.35)]';
      case 'warning':
        return 'bg-[#E8A943]/15 border-[#E8A943] text-[#E8A943]';
      case 'nominal':
      case 'active':
        return 'bg-[#218A45]/15 border-[#218A45] text-[#58B887]';
      case 'neutral':
      default:
        return 'bg-surface-container border-surface-variant text-outline';
    }
  };

  const getDotColor = () => {
    switch (variant) {
      case 'critical':
        return 'bg-primary-container';
      case 'warning':
        return 'bg-[#E8A943]';
      case 'nominal':
      case 'active':
        return 'bg-[#58B887]';
      case 'neutral':
      default:
        return 'bg-outline';
    }
  };

  return (
    <span
      className={`inline-flex items-center gap-1.5 px-2 py-0.5 rounded text-[11px] font-mono uppercase tracking-wider font-semibold border ${getColors()} ${className}`}
    >
      <span
        className={`w-1.5 h-1.5 rounded-full ${getDotColor()} ${pulse ? 'animate-pulse' : ''}`}
      />
      <span>{status}</span>
    </span>
  );
};

