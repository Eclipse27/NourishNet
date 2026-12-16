'use client';
import Link from 'next/link';
import { signOut } from '@/lib/client';
import { LogoMark } from './Logo';
import { useRun } from './RunProvider';

export function MobileHeader({ role, site }: { role: string; site: string }) {
  const { session, view } = useRun();
  return (
    <header className="bg-ink text-paper px-4 pt-4 pb-3">
      <div className="flex items-center justify-between">
        <span className="flex items-center gap-2 font-bold"><LogoMark dark size={18} />NourishNet</span>
        <div className="flex items-center gap-3 text-[13px]">
          {(session.role === 'dispatcher' || session.role === 'admin') && <Link href="/app" className="underline">Dispatch</Link>}
          {session.mode === 'live' && <Link href="/account" className="underline">Account</Link>}
          <button onClick={signOut} className="underline">Sign out</button>
        </div>
      </div>
      <div className="mono text-[11px] text-[#9AA1A8] mt-3">{role} · {session.mode === 'live' ? 'SIGNED IN' : 'RESEARCH VIEW'}</div>
      <div className="mono text-[13px] mt-0.5">{site}</div>
      {view && <div className={`mt-2 text-[11px] mono px-2 py-1 inline-block ${view.kind === 'live' ? 'bg-[#0F766E]' : 'bg-[#7A3A10]'}`}>{view.label}</div>}
      {view?.fallbackReason && <p className="text-[12px] text-[#F5C7A9] mt-1">{view.fallbackReason}</p>}
    </header>
  );
}
