'use client';
import Link from 'next/link';
import { useRouter, useSearchParams } from 'next/navigation';
import { Suspense, useEffect, useState } from 'react';
import { AuthFrame } from '@/components/AuthFrame';
import { ServerStatusLine, useServerStatus } from '@/lib/useServerStatus';

const RESEARCH_ROLES = [
  ['dispatcher', 'Dispatch console'], ['donor', 'Donor kitchen app'], ['ngo', 'NGO app'], ['driver', 'Driver app'],
] as const;

function SignIn() {
  const router = useRouter();
  const params = useSearchParams();
  const { state, config } = useServerStatus();
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [msg, setMsg] = useState('');
  const [busy, setBusy] = useState(false);
  const [demo, setDemo] = useState<{ email: string; role: string }[]>([]);
  const [researchRole, setResearchRole] = useState('dispatcher');

  useEffect(() => {
    if (state === 'online' && config.demo_accounts) {
      fetch('/api/auth/demo-accounts').then((r) => r.json()).then((j) => setDemo(j.accounts || [])).catch(() => {});
    }
  }, [state, config.demo_accounts]);

  const next = params.get('next');

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    setBusy(true); setMsg('');
    const r = await fetch('/api/auth/login', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ email, password }) });
    const j = await r.json().catch(() => ({}));
    setBusy(false);
    if (!r.ok) { setMsg(r.status === 429 ? j.detail : r.status === 503 ? 'The server is still starting. Try again in a few seconds.' : j.detail || 'Sign-in failed'); return; }
    router.push(next && next.startsWith('/') && !j.home.startsWith('/account') ? next : j.home);
    router.refresh();
  }

  async function research() {
    const r = await fetch('/api/auth/recorded', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ role: researchRole }) });
    const j = await r.json();
    router.push(j.home);
    router.refresh();
  }

  return (
    <AuthFrame>
      <div className="grid md:grid-cols-2 gap-10">
        <div>
          <div className="sec">§ Sign in</div>
          <h1 className="mt-3 text-[34px] md:text-[44px] font-semibold tracking-tight leading-[1.08]">Rescue food before the clock runs out.</h1>
          <p className="mt-4 text-[16px] leading-relaxed text-ink2 max-w-[460px]">
            Donor kitchens post surplus, NourishNet predicts how long it stays safe, shares it fairly between NGOs and routes vans so every drop
            arrives with an hour to spare. Every hand-off is recorded in a tamper-evident custody log.
          </p>
          <div className="mt-6 cap" role="status">Server: <ServerStatusLine state={state} /></div>
          {params.get('expired') && <p className="mt-4 tag tag-urgent">Your session expired. Sign in again.</p>}
        </div>
        <div className="flex flex-col gap-5">
          <form onSubmit={submit} className="bg-white border border-ink p-6 flex flex-col gap-3" aria-labelledby="signin-h">
            <h2 id="signin-h" className="font-semibold text-lg">Sign in to your account</h2>
            <div className="field"><label htmlFor="email">Email</label>
              <input id="email" type="email" autoComplete="username" value={email} onChange={(e) => setEmail(e.target.value)} required /></div>
            <div className="field"><label htmlFor="password">Password</label>
              <input id="password" type="password" autoComplete="current-password" value={password} onChange={(e) => setPassword(e.target.value)} required /></div>
            {msg && <p className="tag tag-urgent !whitespace-normal" role="alert">{msg}</p>}
            <button className="btn btn-safe" type="submit" disabled={busy || state === 'offline'}>{busy ? 'Signing in…' : 'Sign in'}</button>
            <p className="text-[14px]">New donor kitchen or NGO? <Link href="/signup" className="underline">Create an account</Link>. Staff accounts are created by an administrator.</p>
            <p className="cap">Forgot your password? Ask your NourishNet administrator to reset it.</p>
            {demo.length > 0 && (
              <details className="cap"><summary className="cursor-pointer">Test accounts on this server</summary>
                <ul className="mt-2">{demo.map((d) => <li key={d.email}><button type="button" className="underline" onClick={() => setEmail(d.email)}>{d.email}</button> · {d.role}</li>)}</ul>
              </details>
            )}
          </form>
          <section className="bg-white border border-rule p-6" aria-labelledby="research-h">
            <h2 id="research-h" className="font-semibold">Explore the research results</h2>
            <p className="text-[14px] text-ink2 mt-1">Read-only replays of the nine audited Phase D scenarios. No account needed; nothing is stored.</p>
            <div className="flex flex-wrap gap-2 mt-3 items-end">
              <div className="field flex-1 min-w-[180px]"><label htmlFor="rr">Open as</label>
                <select id="rr" value={researchRole} onChange={(e) => setResearchRole(e.target.value)}>
                  {RESEARCH_ROLES.map(([v, l]) => <option key={v} value={v}>{l}</option>)}</select></div>
              <button className="btn btn-line" onClick={research}>Open research view</button>
            </div>
          </section>
        </div>
      </div>
    </AuthFrame>
  );
}

export default function Page() {
  return <Suspense><SignIn /></Suspense>;
}
