'use client';
import Link from 'next/link';
import { usePathname } from 'next/navigation';
import { useState, type ReactNode } from 'react';
import { signOut } from '@/lib/client';
import { RECORDED_KEYS } from '@/lib/recorded';
import { SCENARIO_NAMES } from '@/lib/data';
import { RECORDED } from '@/lib/recorded';
import { LogoMark } from './Logo';
import { useRun } from './RunProvider';

export const APP_NAV = [
  ['/app', 'Overview'], ['/app/donations', 'Donations'], ['/app/allocation', 'Allocation'], ['/app/routes', 'Routes'],
  ['/app/partners', 'Partners'], ['/app/trace', 'Traceability'], ['/app/alerts', 'Alerts'],
  ['/app/fleet', 'Fleet'], ['/app/users', 'Users'],
] as const;

export function RunBanner() {
  const { view, session, recordedKey, setRecordedKey } = useRun();
  if (!view) return null;
  const recorded = view.kind === 'recorded';
  return (
    <div className={`px-4 md:px-8 py-2.5 text-[13px] flex flex-wrap items-center gap-x-4 gap-y-2 border-b ${recorded ? 'bg-urgentbg border-[#F3D4BF]' : 'bg-safebg border-[#C9E3DF]'}`}
      role="status">
      <span className="mono font-medium">{view.label}</span>
      <span className="text-ink2">
        {recorded
          ? (view.fallbackReason ?? 'Recorded run: replayed from the audited Phase D results, not a live operation.')
          : `Live pipeline run${view.runtimeSeconds !== undefined ? `, computed in ${view.runtimeSeconds.toFixed(2)} s` : ''}.`}
      </span>
      {recorded && (
        <label className="flex items-center gap-2 ml-auto">
          <span className="mono text-[12px] text-muted">recorded scenario</span>
          <select className="border border-ink bg-white px-2 py-1 text-[13px]" value={recordedKey}
            onChange={(e) => setRecordedKey(e.target.value)} aria-label="Recorded scenario">
            {RECORDED_KEYS.map((k) => <option key={k} value={k}>{k} · {SCENARIO_NAMES[RECORDED[k].scenario_id]}</option>)}
          </select>
        </label>
      )}
      {session.mode === 'recorded' && <span className="tag tag-base">RESEARCH VIEW · READ-ONLY</span>}
    </div>
  );
}

export function AppShell({ children }: { children: ReactNode }) {
  const path = usePathname();
  const { session } = useRun();
  const [open, setOpen] = useState(false);
  return (
    <div className="min-h-screen md:flex bg-paper">
      <aside className={`side bg-side text-[#F6F6F3] md:w-[232px] md:h-screen md:overflow-y-auto md:sticky md:top-0 md:self-start flex-col shrink-0 ${open ? 'flex' : 'hidden md:flex'}`}
        aria-label="Dispatch navigation">
        <div className="px-4 h-16 flex items-center gap-2.5 font-bold border-b border-[#2A2F36]">
          <LogoMark dark />NourishNet
        </div>
        <div className="px-4 py-3 mono text-[11px] text-[#9AA1A8] border-b border-[#2A2F36]">
          {session.role.toUpperCase()} · {session.mode === 'live' ? 'SIGNED IN' : 'RESEARCH VIEW'}
          <div className="text-[#C9CDD1] text-[12px] mt-1 font-sans normal-case truncate">{session.name}</div>
        </div>
        <nav className="py-2 flex flex-col">
          {APP_NAV.map(([href, label]) => (
            <Link key={href} href={href} aria-current={path === href ? 'page' : undefined} onClick={() => setOpen(false)}>{label}</Link>
          ))}
        </nav>
        <div className="mt-auto border-t border-[#2A2F36] py-2 flex flex-col">
          <Link href="/m/donor">Donor app</Link>
          <Link href="/m/ngo">NGO app</Link>
          <Link href="/m/driver">Driver app</Link>
          <Link href="/">Project site</Link>
          {session.mode === 'live' && <Link href="/account">My account</Link>}
          <button onClick={signOut} className="text-left text-[#C9CDD1] hover:text-white px-[17px] py-2.5 text-sm">Sign out</button>
        </div>
      </aside>
      <div className="flex-1 min-w-0">
        <div className="md:hidden h-14 bg-side text-white flex items-center px-4 gap-3">
          <button className="btn btn-line" style={{ minHeight: 36 }} aria-expanded={open} onClick={() => setOpen(!open)}>Menu</button>
          <span className="font-bold">NourishNet</span>
        </div>
        <RunBanner />
        <main id="main" className="px-4 md:px-8 py-7 max-w-[1240px]">{children}</main>
      </div>
    </div>
  );
}
