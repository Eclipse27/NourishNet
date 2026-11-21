'use client';

import React, { useState } from 'react';

export interface ColumnDef<T> {
  key: string;
  header: string;
  align?: 'left' | 'center' | 'right';
  width?: string;
  render?: (row: T) => React.ReactNode;
}

interface TelemetryTableProps<T> {
  columns: ColumnDef<T>[];
  data: T[];
  keyField: keyof T;
  searchPlaceholder?: string;
  title?: string;
  subtitle?: string;
  emptyMessage?: string;
  onRowClick?: (row: T) => void;
  actions?: React.ReactNode;
}

export function TelemetryTable<T extends Record<string, any>>({
  columns,
  data,
  keyField,
  searchPlaceholder = 'Search records...',
  title,
  subtitle,
  emptyMessage = 'No operational records found.',
  onRowClick,
  actions,
}: TelemetryTableProps<T>) {
  const [searchTerm, setSearchTerm] = useState('');
  const [sortKey, setSortKey] = useState<string | null>(null);
  const [sortAsc, setSortAsc] = useState(true);

  // Filter rows
  const filteredData = data.filter((row) => {
    if (!searchTerm.trim()) return true;
    const term = searchTerm.toLowerCase();
    return Object.values(row).some((val) => {
      if (val === null || val === undefined) return false;
      return String(val).toLowerCase().includes(term);
    });
  });

  // Sort rows
  const sortedData = [...filteredData].sort((a, b) => {
    if (!sortKey) return 0;
    const aVal = a[sortKey];
    const bVal = b[sortKey];
    if (aVal === bVal) return 0;
    if (typeof aVal === 'number' && typeof bVal === 'number') {
      return sortAsc ? aVal - bVal : bVal - aVal;
    }
    return sortAsc
      ? String(aVal).localeCompare(String(bVal))
      : String(bVal).localeCompare(String(aVal));
  });

  const handleSort = (key: string) => {
    if (sortKey === key) {
      setSortAsc(!sortAsc);
    } else {
      setSortKey(key);
      setSortAsc(true);
    }
  };

  return (
    <div className="w-full bg-surface-container-lowest border border-surface-variant rounded overflow-hidden flex flex-col">
      {/* Table Header / Action Strip */}
      {(title || searchPlaceholder || actions) && (
        <div className="p-3 bg-surface-container-low border-b border-surface-variant flex flex-wrap items-center justify-between gap-3">
          {title && (
            <div>
              <h2 className="font-display text-sm font-bold uppercase tracking-wider text-on-surface">
                {title}
              </h2>
              {subtitle && (
                <p className="font-mono text-[11px] text-outline mt-0.5">
                  {subtitle}
                </p>
              )}
            </div>
          )}

          <div className="flex items-center gap-2 flex-1 max-w-sm ml-auto">
            <div className="relative w-full">
              <span className="material-symbols-outlined absolute left-2.5 top-1/2 -translate-y-1/2 text-outline text-[16px]">
                search
              </span>
              <input
                type="text"
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                placeholder={searchPlaceholder}
                className="w-full h-8 pl-8 pr-3 bg-surface-container-lowest border border-surface-variant rounded font-mono text-xs text-on-surface placeholder:text-outline focus:outline-none focus:border-primary-container transition-all"
              />
            </div>
            {actions}
          </div>
        </div>
      )}

      {/* Table Body */}
      <div className="overflow-x-auto">
        <table className="w-full text-left border-collapse">
          <thead>
            <tr className="h-8 bg-surface-container border-b border-surface-variant text-[11px] font-display uppercase tracking-wider text-outline font-semibold">
              {columns.map((col) => (
                <th
                  key={col.key}
                  onClick={() => handleSort(col.key)}
                  className={`px-3 py-1.5 cursor-pointer hover:text-on-surface transition-colors select-none ${
                    col.align === 'right' ? 'text-right' : col.align === 'center' ? 'text-center' : 'text-left'
                  } ${col.width || ''}`}
                >
                  <span className="inline-flex items-center gap-1">
                    <span>{col.header}</span>
                    {sortKey === col.key && (
                      <span className="text-primary text-[10px]">
                        {sortAsc ? '▲' : '▼'}
                      </span>
                    )}
                  </span>
                </th>
              ))}
            </tr>
          </thead>
          <tbody className="divide-y divide-[#232D27]">
            {sortedData.length === 0 ? (
              <tr>
                <td colSpan={columns.length} className="px-4 py-8 text-center text-xs font-mono text-outline">
                  {emptyMessage}
                </td>
              </tr>
            ) : (
              sortedData.map((row) => (
                <tr
                  key={String(row[keyField])}
                  onClick={() => onRowClick && onRowClick(row)}
                  className={`h-9 hover:bg-surface-container transition-colors group ${
                    onRowClick ? 'cursor-pointer hover:border-l-2 hover:border-l-primary-container' : ''
                  }`}
                >
                  {columns.map((col) => (
                    <td
                      key={col.key}
                      className={`px-3 py-1.5 text-xs text-on-surface ${
                        col.align === 'right' ? 'text-right tabular-nums font-mono' : col.align === 'center' ? 'text-center' : 'text-left'
                      }`}
                    >
                      {col.render ? col.render(row) : String(row[col.key] ?? '—')}
                    </td>
                  ))}
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>

      {/* Table Footer Telemetry Count */}
      <div className="px-3 py-1.5 bg-surface-container-low border-t border-surface-variant flex items-center justify-between text-[11px] font-mono text-outline">
        <span>Showing {sortedData.length} of {data.length} records</span>
        <span className="uppercase text-[10px]">Tabular Telemetry Mode</span>
      </div>
    </div>
  );
}

