'use client';
import dynamic from 'next/dynamic';
import Link from 'next/link';
import { useState } from 'react';
import { AuthFrame } from '@/components/AuthFrame';
import { ServerStatusLine, useServerStatus } from '@/lib/useServerStatus';

const Picker = dynamic(() => import('@/components/LocationPickerInner'), { ssr: false, loading: () => <div className="bg-well border border-rule" style={{ height: 260 }} /> });
const CATS = [['Cooked_Meals', 'Cooked meals'], ['Bakery_Pastry', 'Bakery'], ['Fresh_Produce', 'Fresh produce'], ['Dairy_Paneer', 'Dairy / paneer'], ['Packaged_Pantry', 'Packaged pantry']];

function pwProblems(pw: string, email: string) {
  const p: string[] = [];
  if (pw.length < 10) p.push('at least 10 characters');
  if (/^\d+$/.test(pw) || /^[A-Za-z]+$/.test(pw)) p.push('letters and numbers or symbols');
  if (email && pw.toLowerCase() === email.toLowerCase()) p.push('different from your email');
  return p;
}

export default function SignUp() {
  const { state, config } = useServerStatus();
  const [role, setRole] = useState<'donor' | 'ngo'>('donor');
  const [f, setF] = useState({ name: '', email: '', phone: '', password: '', password2: '', site: '', zone: '', capacity: '200', storage: '200', demand: '60' });
  const [lat, setLat] = useState<number | null>(null);
  const [lon, setLon] = useState<number | null>(null);
  const [cats, setCats] = useState<string[]>(CATS.map((c) => c[0]));
  const [agree, setAgree] = useState(false);
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState('');
  const [done, setDone] = useState('');
  const set = (k: keyof typeof f) => (e: React.ChangeEvent<HTMLInputElement>) => setF({ ...f, [k]: e.target.value });
  const probs = pwProblems(f.password, f.email);

  function locate() {
    if (!navigator.geolocation) { setErr('This browser cannot share its location. Click the map instead.'); return; }
    navigator.geolocation.getCurrentPosition((p) => { setLat(Number(p.coords.latitude.toFixed(5))); setLon(Number(p.coords.longitude.toFixed(5))); },
      () => setErr('Location permission was denied. Click your site on the map instead.'));
  }

  async function submit(e: React.FormEvent) {
    e.preventDefault(); setErr('');
    if (probs.length) { setErr('Password needs ' + probs.join(', ') + '.'); return; }
    if (f.password !== f.password2) { setErr('The two passwords do not match.'); return; }
    if (lat === null || lon === null) { setErr('Set your site location: click the map or use your current location.'); return; }
    if (role === 'ngo' && cats.length === 0) { setErr('Choose at least one food type you can accept.'); return; }
    setBusy(true);
    const body = {
      role, name: f.name, email: f.email, phone: f.phone || null, password: f.password,
      site: { name: f.site, zone: f.zone, lat, lon, capacity_kg: Number(f.capacity), storage_capacity_kg: Number(f.storage), daily_demand_kg: Number(f.demand), accepted_categories: cats },
    };
    const r = await fetch('/api/auth/register', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(body) });
    const j = await r.json().catch(() => ({}));
    setBusy(false);
    if (!r.ok) { setErr(typeof j.detail === 'string' ? j.detail : Array.isArray(j.detail) ? j.detail.map((d: any) => d.msg).join('; ') : 'Registration failed'); return; }
    setDone(j.message);
  }

  if (done) return (
    <AuthFrame>
      <div className="max-w-[560px] bg-white border border-ink p-6">
        <div className="sec">§ Registration received</div>
        <h1 className="text-[30px] font-semibold mt-2">Thank you.</h1>
        <p className="mt-3 text-ink2" role="status">{done}</p>
        <p className="mt-3 text-[14px] text-ink2">A dispatcher checks every new kitchen and NGO before it can post or receive food. You can sign in with {f.email} once it is approved.</p>
        <Link href="/signin" className="btn btn-ink mt-5">Back to sign in</Link>
      </div>
    </AuthFrame>
  );

  return (
    <AuthFrame>
      <div className="sec">§ Create an account</div>
      <h1 className="mt-2 text-[32px] md:text-[40px] font-semibold tracking-tight">Join the NourishNet network</h1>
      <p className="mt-2 text-ink2 max-w-[700px]">For donor kitchens with surplus food and NGOs that serve it. Every registration is verified by a dispatcher before it goes live. Drivers and dispatchers are added by an administrator.</p>
      <p className="cap mt-2" role="status">Server: <ServerStatusLine state={state} /></p>
      {state === 'online' && config.allow_self_signup === false ? <p className="tag tag-urgent mt-4">Self sign-up is closed on this server. Contact the NourishNet team.</p> : (
        <form onSubmit={submit} className="grid lg:grid-cols-2 gap-6 mt-6">
          <fieldset className="bg-white border border-rule p-5 flex flex-col gap-3">
            <legend className="px-1 font-semibold">1 · Who you are</legend>
            <div role="radiogroup" aria-label="Account type" className="seg w-full [&>button]:flex-1 [&>button]:justify-center">
              <button type="button" role="radio" aria-checked={role === 'donor'} onClick={() => setRole('donor')}>Donor kitchen</button>
              <button type="button" role="radio" aria-checked={role === 'ngo'} onClick={() => setRole('ngo')}>NGO / shelter</button>
            </div>
            <div className="field"><label htmlFor="name">Contact person</label><input id="name" required minLength={2} autoComplete="name" value={f.name} onChange={set('name')} /></div>
            <div className="field"><label htmlFor="email">Email (your sign-in)</label><input id="email" type="email" required autoComplete="email" value={f.email} onChange={set('email')} /></div>
            <div className="field"><label htmlFor="phone">Phone (optional, for verification)</label><input id="phone" type="tel" autoComplete="tel" value={f.phone} onChange={set('phone')} /></div>
            <div className="field"><label htmlFor="pw">Password</label><input id="pw" type="password" required autoComplete="new-password" value={f.password} onChange={set('password')} aria-describedby="pw-help" /></div>
            <p id="pw-help" className={`cap ${f.password && probs.length ? 'text-urgenttext' : ''}`}>{f.password && probs.length ? 'Needs ' + probs.join(', ') : 'At least 10 characters with letters and numbers or symbols.'}</p>
            <div className="field"><label htmlFor="pw2">Repeat password</label><input id="pw2" type="password" required autoComplete="new-password" value={f.password2} onChange={set('password2')} /></div>
          </fieldset>
          <fieldset className="bg-white border border-rule p-5 flex flex-col gap-3">
            <legend className="px-1 font-semibold">2 · Your {role === 'donor' ? 'kitchen' : 'organisation'}</legend>
            <div className="field"><label htmlFor="site">{role === 'donor' ? 'Kitchen / business name' : 'Organisation name'}</label><input id="site" required minLength={2} value={f.site} onChange={set('site')} /></div>
            <div className="field"><label htmlFor="zone">Area / locality</label><input id="zone" value={f.zone} onChange={set('zone')} placeholder="e.g. Tambaram" /></div>
            <div>
              <div className="flex justify-between items-end gap-2"><span className="font-mono text-[12px] text-muted">Location: click the map</span>
                <button type="button" className="underline text-[13px]" onClick={locate}>Use my current location</button></div>
              <div className="mt-1.5"><Picker lat={lat} lon={lon} onPick={(a, b) => { setLat(a); setLon(b); }} /></div>
              <p className="cap mt-1" aria-live="polite">{lat !== null ? `Selected ${lat}, ${lon}` : 'No location selected yet.'}</p>
            </div>
            {role === 'donor' ? (
              <div className="field"><label htmlFor="cap">Typical surplus capacity, kg/day</label><input id="cap" type="number" min={1} value={f.capacity} onChange={set('capacity')} /></div>
            ) : (
              <>
                <div className="grid grid-cols-2 gap-3">
                  <div className="field"><label htmlFor="dem">Daily need, kg</label><input id="dem" type="number" min={0} value={f.demand} onChange={set('demand')} /></div>
                  <div className="field"><label htmlFor="sto">Storage, kg</label><input id="sto" type="number" min={1} value={f.storage} onChange={set('storage')} /></div>
                </div>
                <fieldset><legend className="font-mono text-[12px] text-muted mb-1">Food you can accept</legend>
                  <div className="flex flex-wrap gap-x-4 gap-y-1">{CATS.map(([v, l]) => (
                    <label key={v} className="flex items-center gap-2 text-[14px]"><input type="checkbox" className="w-4 h-4" checked={cats.includes(v)} onChange={(e) => setCats(e.target.checked ? [...cats, v] : cats.filter((c) => c !== v))} />{l}</label>
                  ))}</div></fieldset>
              </>
            )}
          </fieldset>
          <div className="lg:col-span-2 flex flex-col gap-3">
            <label className="flex items-start gap-2 text-[14px]"><input type="checkbox" className="w-4 h-4 mt-1" checked={agree} onChange={(e) => setAgree(e.target.checked)} required />
              <span>I confirm the details are accurate and agree that NourishNet stores them to coordinate food rescue, as described in the <Link href="/privacy" className="underline">privacy notice</Link>.</span></label>
            {err && <p className="tag tag-urgent !whitespace-normal" role="alert">{err}</p>}
            <div className="flex flex-wrap gap-3 items-center">
              <button className="btn btn-safe" type="submit" disabled={busy || state === 'offline'}>{busy ? 'Submitting…' : 'Submit registration'}</button>
              <Link href="/signin" className="underline text-[14px]">Already registered? Sign in</Link>
            </div>
          </div>
        </form>
      )}
    </AuthFrame>
  );
}
