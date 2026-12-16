'use client';
import type { ReactNode } from 'react';
import { useRun } from './RunProvider';

export function Loading() {
  return <p className="cap" role="status">Loading run…</p>;
}

export function PageTitle({ kicker, title, children }: { kicker?: string; title: string; children?: ReactNode }) {
  const { view } = useRun();
  return (
    <div className="mb-6">
      <div className="kicker">{kicker ?? view?.label}</div>
      <h1 className="mt-1.5 text-[30px] md:text-[34px] font-semibold tracking-tight leading-tight">{title}</h1>
      {children && <div className="mt-2 text-[15px] text-ink2 max-w-[820px] leading-relaxed">{children}</div>}
    </div>
  );
}

export function Kpi({ k, v, d, tone }: { k: string; v: ReactNode; d?: ReactNode; tone?: 'safe' | 'urgent' }) {
  return (
    <div className="bg-white border border-rule p-4">
      <div className="kicker">{k}</div>
      <div className={`mono text-[22px] xl:text-[24px] whitespace-nowrap font-medium mt-1 ${tone === 'safe' ? 'text-safe' : tone === 'urgent' ? 'text-urgenttext' : ''}`}>{v}</div>
      {d && <div className="text-[13px] text-ink2 mt-0.5">{d}</div>}
    </div>
  );
}

export function StatusTag({ s }: { s: string }) {
  const map: Record<string, string> = {
    SAFE: 'tag-safe', RECEIVED: 'tag-safe', DELIVERED: 'tag-safe', PICKED_UP: 'tag-ink', PLANNED: 'tag-base',
    HELD_BACK: 'tag-urgent', EXPIRED: 'tag-urgent', REJECTED: 'tag-urgent',
    ACTIVE: 'tag-safe', PENDING: 'tag-urgent', DISABLED: 'tag-base', OPEN: 'tag-base', ALLOCATED: 'tag-ink', CANCELLED: 'tag-base',
  };
  return <span className={`tag ${map[s] ?? 'tag-base'}`}>{s.replace('_', ' ')}</span>;
}
