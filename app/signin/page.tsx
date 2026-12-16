'use client';
import { useRouter, useSearchParams } from 'next/navigation';
import { Suspense, useEffect, useState } from 'react';
import { Logo } from '@/components/Logo';

const ROLES = [
  { role: 'dispatcher', code: 'DSP', name: 'Dispatcher', desc: 'Plans allocation and routes for the day', dev: 'desktop', email: 'dispatch@demo.nourishnet.local' },
  { role: 'donor', code: 'DON', name: 'Donor kitchen', desc: 'Posts surplus food and tracks pickups', dev: 'phone', email: 'donor.d03@demo.nourishnet.local' },
  { role: 'ngo', code: 'NGO', name: 'Partner NGO', desc: 'Sees incoming food and confirms receipt', dev: 'phone', email: 'ngo.n03@demo.nourishnet.local' },
  { role: 'driver', code: 'DRV', name: 'Driver', desc: 'Follows the route and scans hand-offs', dev: 'phone', email: 'driver.v04@demo.nourishnet.local' },
  { role: 'admin', code: 'ADM', name: 'Administrator', desc: 'Everything, including deletes', dev: 'desktop', email: 'admin@demo.nourishnet.local' },
] as const;

function SignIn() {
  const router = useRouter();
  const params = useSearchParams();
  const [online, setOnline] = useState<boolean | null>(null);
  const [i, setI] = useState(0);
  const [email, setEmail] = useState<string>(ROLES[0].email);
  const [password, setPassword] = useState('');
  const [msg, setMsg] = useState('');
  const [busy, setBusy] = useState(false);
  const showHint = process.env.NEXT_PUBLIC_SHOW_DEMO_PASSWORD !== '0';

  useEffect(() => {
    fetch('/api/auth/demo-accounts').then((r) => r.json()).then((j) => setOnline(!!j.online)).catch(() => setOnline(false));
  }, []);

  const pick = (k: number) => { setI(k); setEmail(ROLES[k].email); setMsg(''); };
  const next = params.get('next');

  async function live(e: React.FormEvent) {
    e.preventDefault();
    setBusy(true); setMsg('');
    const r = await fetch('/api/auth/login', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ email, password }) });
    const j = await r.json().catch(() => ({}));
    setBusy(false);
    if (!r.ok) { setMsg(j.detail || 'Sign-in failed'); if (r.status === 503) setOnline(false); return; }
    router.push(next && next.startsWith('/') ? next : j.home);
    router.refresh();
  }

  async function recorded() {
    const role = ROLES[i].role === 'admin' ? 'dispatcher' : ROLES[i].role;
    const r = await fetch('/api/auth/recorded', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ role }) });
    const j = await r.json();
    router.push(j.home);
    router.refresh();
  }

  return (
    <div className="min-h-screen gridbg">
      <header className="border-b border-rule bg-paper">
        <div className="max-w-page mx-auto px-4 md:px-10 h-16 flex items-center"><Logo /></div>
      </header>
      <main id="main" className="max-w-[1080px] mx-auto px-4 md:px-10 py-12 grid md:grid-cols-[1fr_1fr] gap-10">
        <div>
          <div className="sec">§ Demo workspace</div>
          <h1 className="mt-3 text-[36px] md:text-[44px] font-semibold tracking-tight leading-[1.08]">Pick a role to see the system from that seat.</h1>
          <p className="mt-4 text-[16px] leading-relaxed text-ink2 max-w-[460px]">
            Every account here is a demo account with no real person or organisation behind it. Sign in to the live API to run
            the pipeline and record hand-offs, or browse recorded runs read-only.
          </p>
          {params.get('expired') && <p className="mt-4 tag tag-urgent">Your session expired. Sign in again.</p>}
          <div className="mt-6 cap">
            API status: {online === null ? 'checking…' : online ? <span className="text-safe">online</span> : <span className="text-urgenttext">offline — recorded runs only</span>}
          </div>
        </div>
        <div className="bg-white border border-ink p-6">
          <div className="kicker mb-3" id="role-label">CHOOSE A ROLE</div>
          <div role="radiogroup" aria-labelledby="role-label" className="flex flex-col">
            {ROLES.map((r, k) => (
              <button key={r.role} role="radio" aria-checked={i === k} onClick={() => pick(k)}
                className={`text-left flex items-center gap-4 px-4 py-3 border-b border-rule2 ${i === k ? 'bg-ink text-white' : 'hover:bg-well'}`}>
                <span className="mono text-[12px] w-9 opacity-80">{r.code}</span>
                <span className="flex-1"><span className="font-semibold block">{r.name}</span><span className="text-[13px] opacity-80">{r.desc}</span></span>
                <span className="mono text-[11px] opacity-70">{r.dev}</span>
              </button>
            ))}
          </div>
          <form onSubmit={live} className="mt-5 flex flex-col gap-3">
            <div className="field"><label htmlFor="email">Email</label>
              <input id="email" type="email" autoComplete="username" value={email} onChange={(e) => setEmail(e.target.value)} required /></div>
            <div className="field"><label htmlFor="password">Password</label>
              <input id="password" type="password" autoComplete="current-password" value={password} onChange={(e) => setPassword(e.target.value)} required /></div>
            {showHint && <p className="cap">Seeded demo password: <span className="mono">demo1234</span> unless DEMO_PASSWORD was changed on the API.</p>}
            {msg && <p className="tag tag-urgent" role="alert">{msg}</p>}
            <button className="btn btn-safe" type="submit" disabled={busy || online === false}>{busy ? 'Signing in…' : `Sign in as ${ROLES[i].name.toLowerCase()} →`}</button>
          </form>
          <div className="mt-4 pt-4 border-t border-rule2">
            <button className="btn btn-line w-full" onClick={recorded} disabled={ROLES[i].role === 'admin'}>Browse recorded runs as {ROLES[i].role === 'admin' ? 'dispatcher' : ROLES[i].name.toLowerCase()} (read-only)</button>
            <p className="cap mt-2">Recorded runs replay Phase D scenarios 1–9 from results/phase_d/csv/. No API needed.</p>
          </div>
        </div>
      </main>
    </div>
  );
}

export default function Page() {
  return <Suspense><SignIn /></Suspense>;
}
