'use client';
import Link from 'next/link';
import { useRun } from '@/components/RunProvider';
import { Loading, PageTitle } from '@/components/ui';
import { fmt } from '@/lib/data';
import { INVARIANT_LABELS, lotStats, ngoStats } from '@/lib/runStats';

type Alert = { level: 'HIGH' | 'INFO' | 'OK'; title: string; body: string; ids?: string[]; href: string; link: string };

export default function Alerts() {
  const { view, loading } = useRun();
  if (loading || !view) return <Loading />;
  const r = view.run, m = r.metrics;
  const held = r.shipments.filter((s) => s.status === 'HELD_BACK');
  const expired = r.shipments.filter((s) => s.status === 'EXPIRED');
  const lots = lotStats(r);
  const shortest = [...lots].sort((a, b) => a.shelf_life_hours - b.shelf_life_hours)[0];
  const losers = ngoStats(r).filter((n) => n.heldCount > 0).sort((a, b) => b.held - a.held).slice(0, 2);
  const failed = Object.entries(r.invariants).filter(([, ok]) => !ok);
  const longest = [...r.routes].sort((a, b) => b.duration_min - a.duration_min)[0];
  const A: Alert[] = [];
  if (held.length) A.push({ level: 'HIGH', title: `${held.length} drops held back`, body: `${fmt(m.unserved_allocated_kg)} kg allocated but not dispatched: no tour could keep ${r.safety_buffer_min} min spare.${losers.length ? ` ${losers.map((l) => l.code).join(' and ')} lose most of it.` : ''}`, ids: held.map((s) => s.code), href: '/app/allocation', link: 'Review in Allocation →' });
  if (expired.length) A.push({ level: 'HIGH', title: `${expired.length} drops past margin`, body: `${fmt(m.expired_delivered_kg)} kg would arrive inside the safety buffer.`, ids: expired.map((s) => s.code), href: '/app/routes', link: 'Open routes →' });
  if (shortest && shortest.shelf_life_hours < 4) A.push({ level: 'HIGH', title: `Short shelf life: ${shortest.code}`, body: `${shortest.label}: ${fmt(shortest.quantity_kg)} kg ${shortest.category_label.toLowerCase()} at ${shortest.ambient_temp_c ?? '—'} °C with ${shortest.shelf_life_hours} h left. ${shortest.ships.filter((s) => s.status === 'HELD_BACK').length} of its ${shortest.ships.length} drops were held back.`, ids: [shortest.code], href: '/app/donations', link: 'Open lot →' });
  if (r.rejections.length) A.push({ level: 'INFO', title: `${r.rejections.length} candidate drops rejected at allocation`, body: Array.from(new Set(r.rejections.map((x) => x.rejection_reason.replace(/_/g, ' ').toLowerCase()))).join('; '), href: '/app/allocation', link: 'Review in Allocation →' });
  if (failed.length) A.push({ level: 'HIGH', title: 'Verify stage failed', body: `Failed: ${failed.map(([k]) => INVARIANT_LABELS[k] ?? k).join(', ')}. The plan is flagged and should not be shipped as is.`, href: '/app', link: 'Overview →' });
  else A.push({ level: 'OK', title: 'Invariants passed', body: Object.keys(r.invariants).map((k) => INVARIANT_LABELS[k] ?? k).join(', ') + '.', href: '/system', link: 'System page →' });
  if (longest) A.push({ level: longest.duration_min > 480 ? 'HIGH' : 'OK', title: longest.duration_min > 480 ? 'A tour exceeds the 8-hour shift' : 'All tours inside the 8-hour shift', body: `Longest tour ${longest.code}, ${Math.round(longest.duration_min)} min (${Math.round(Math.abs(480 - longest.duration_min))} min ${longest.duration_min > 480 ? 'over' : 'under'} the 480-min limit).`, href: '/app/routes', link: 'Open routes →' });
  const count = (l: string) => A.filter((a) => a.level === l).length;
  return (
    <>
      <PageTitle title="Alerts">Raised from this run&apos;s verify stage and shelf-life rules. Nothing here is a push notification; vehicle telemetry is not connected.</PageTitle>
      <div className="mono text-[13px] flex gap-4 mb-4"><span className="text-urgenttext">{count('HIGH')} HIGH</span><span>{count('INFO')} INFO</span><span className="text-safe">{count('OK')} OK</span></div>
      <ul className="flex flex-col gap-3">
        {A.map((a) => (
          <li key={a.title} className="bg-white border border-rule p-4 grid md:grid-cols-[80px_minmax(0,1fr)_auto] gap-3 items-start">
            <span className={`tag ${a.level === 'HIGH' ? 'tag-urgent' : a.level === 'OK' ? 'tag-safe' : 'tag-base'} justify-self-start`}>{a.level}</span>
            <div><div className="font-semibold">{a.title}</div><p className="text-[14px] text-ink2 mt-1">{a.body}</p>
              {a.ids && <div className="mono text-[12px] text-muted mt-1 break-words">{a.ids.slice(0, 20).join(' ')}{a.ids.length > 20 ? ' …' : ''}</div>}</div>
            <Link href={a.href} className="text-[14px] underline">{a.link}</Link>
          </li>
        ))}
      </ul>
    </>
  );
}
