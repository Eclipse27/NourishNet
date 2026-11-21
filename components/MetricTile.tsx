import React from 'react';

interface MetricTileProps {
  label: string;
  value: string | number;
  unit?: string;
  subtext?: string;
  icon?: string;
  trend?: string;
  trendType?: 'positive' | 'negative' | 'neutral';
  highlight?: boolean;
  progressPct?: number;
}

export const MetricTile: React.FC<MetricTileProps> = ({
  label,
  value,
  unit,
  subtext,
  icon,
  trend,
  trendType = 'neutral',
  highlight = false,
  progressPct,
}) => {
  const getTrendColor = () => {
    if (trendType === 'positive') return 'text-[#58B887]';
    if (trendType === 'negative') return 'text-primary';
    return 'text-outline';
  };

  return (
    <div
      className={`p-3.5 rounded border transition-colors flex flex-col justify-between ${
        highlight
          ? 'bg-surface-container border-primary-container/40 shadow-[0_0_12px_rgba(227,38,54,0.15)]'
          : 'bg-surface-container border-surface-variant hover:border-[#ac8886]/40'
      }`}
    >
      <div className="flex items-center justify-between mb-1.5">
        <span className="font-display text-[11px] uppercase tracking-wider text-outline font-semibold">
          {label}
        </span>
        {icon && (
          <span className="material-symbols-outlined text-[16px] text-outline">
            {icon}
          </span>
        )}
      </div>

      <div className="flex items-baseline gap-1.5 my-1">
        <span className="font-display text-2xl font-bold tracking-tight text-on-surface tabular-nums">
          {value}
        </span>
        {unit && (
          <span className="font-mono text-xs text-outline uppercase font-medium">
            {unit}
          </span>
        )}
        {trend && (
          <span className={`ml-auto font-mono text-[11px] font-bold ${getTrendColor()}`}>
            {trend}
          </span>
        )}
      </div>

      {progressPct !== undefined && (
        <div className="w-full bg-surface-container-lowest h-1 rounded overflow-hidden mt-1.5 mb-1">
          <div
            className={`h-full transition-all duration-500 ${
              highlight ? 'bg-primary-container' : 'bg-[#58B887]'
            }`}
            style={{ width: `${Math.min(100, Math.max(0, progressPct))}%` }}
          />
        </div>
      )}

      {subtext && (
        <div className="mt-1 font-mono text-[11px] text-outline truncate flex items-center gap-1.5">
          <span>{subtext}</span>
        </div>
      )}
    </div>
  );
};

