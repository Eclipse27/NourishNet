'use client';
import { useRouter } from 'next/navigation';
import { useState } from 'react';
import { signOut } from '@/lib/client';

export function AccountForm({ forced }: { forced: boolean }) {
  const router = useRouter();
  const [cur, setCur] = useState('');
  const [pw, setPw] = useState('');
  const [pw2, setPw2] = useState('');
  const [msg, setMsg] = useState<{ ok: boolean; t: string } | null>(null);
  const [busy, setBusy] = useState(false);
  async function submit(e: React.FormEvent) {
    e.preventDefault(); setMsg(null);
    if (pw !== pw2) { setMsg({ ok: false, t: 'The new passwords do not match.' }); return; }
    setBusy(true);
    const r = await fetch('/api/auth/change-password', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ current_password: cur, new_password: pw }) });
    const j = await r.json().catch(() => ({}));
    setBusy(false);
    if (!r.ok) { setMsg({ ok: false, t: j.detail || 'Could not change the password.' }); return; }
    setCur(''); setPw(''); setPw2('');
    setMsg({ ok: true, t: 'Password changed.' });
    if (forced) { router.push(j.home); router.refresh(); }
  }
  return (
    <>
      <form onSubmit={submit} className="bg-white border border-ink p-6 mt-6 flex flex-col gap-3" aria-labelledby="pw-h">
        <h2 id="pw-h" className="font-semibold text-lg">Change password</h2>
        <div className="field"><label htmlFor="cur">Current password</label><input id="cur" type="password" autoComplete="current-password" required value={cur} onChange={(e) => setCur(e.target.value)} /></div>
        <div className="field"><label htmlFor="npw">New password</label><input id="npw" type="password" autoComplete="new-password" required minLength={10} value={pw} onChange={(e) => setPw(e.target.value)} /></div>
        <div className="field"><label htmlFor="npw2">Repeat new password</label><input id="npw2" type="password" autoComplete="new-password" required value={pw2} onChange={(e) => setPw2(e.target.value)} /></div>
        <p className="cap">At least 10 characters with letters and numbers or symbols.</p>
        {msg && <p role="status" className={`tag ${msg.ok ? 'tag-safe' : 'tag-urgent'} !whitespace-normal`}>{msg.t}</p>}
        <button className="btn btn-safe" disabled={busy}>{busy ? 'Saving…' : 'Save new password'}</button>
      </form>
      <div className="flex gap-3 mt-5">
        {!forced && <button className="btn btn-line" onClick={() => router.back()}>Back</button>}
        <button className="btn btn-line" onClick={signOut}>Sign out</button>
      </div>
    </>
  );
}
