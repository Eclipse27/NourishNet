'use client';
import { useCallback, useEffect, useState } from 'react';
import { MobileHeader } from '@/components/MobileHeader';
import { Qr } from '@/components/Qr';
import { useRun } from '@/components/RunProvider';
import { Loading, StatusTag } from '@/components/ui';
import { api } from '@/lib/client';
import { siteById } from '@/lib/data';

const CATS = [['Cooked_Meals', 'Cooked meals'], ['Bakery_Pastry', 'Bakery'], ['Fresh_Produce', 'Fresh produce'], ['Dairy_Paneer', 'Dairy / paneer'], ['Packaged_Pantry', 'Packaged pantry']];

export default function DonorApp() {
  const { session, view, loading } = useRun();
  const donorId = session.donor_id || 'DON_03';
  const site = siteById(donorId);
  const live = session.mode === 'live' && view?.kind === 'live';
  const [tab, setTab] = useState<'pickups' | 'post'>('pickups');
  const [mine, setMine] = useState<any[]>([]);
  const [ships, setShips] = useState<any[]>([]);
  const [qrFor, setQrFor] = useState<{ code: string; payload: string } | null>(null);
  const [form, setForm] = useState({ food_category: 'Cooked_Meals', quantity_kg: 20, prepared_hours_ago: 1, ambient_temp_c: 30, storage_type: 'Insulated Container' });
  const [msg, setMsg] = useState('');

  const load = useCallback(() => {
    if (session.mode !== 'live') return;
    api('/donations').then(setMine).catch(() => {});
    if (view?.kind === 'live') api(`/shipments?run_id=${view.runId}`).then(setShips).catch(() => {});
  }, [session.mode, view]);
  useEffect(() => { load(); }, [load]);

  if (loading || !view) return <Loading />;
  const recShips = view.run.shipments.filter((s) => s.donor_id.split('#')[0] === donorId);
  const lot = view.run.lots.find((l) => l.donor_id.split('#')[0] === donorId);

  async function post(e: React.FormEvent) {
    e.preventDefault(); setMsg('');
    if (session.mode !== 'live') { setMsg('Read-only demo: sign in to the live API to post surplus.'); return; }
    try {
      const d = await api('/donations', { method: 'POST', body: JSON.stringify({ ...form, donor_id: session.role === 'donor' ? undefined : donorId }) });
      setMsg(`Posted lot #${d.id}: ${d.quantity_kg} kg. Model shelf life ${d.predicted_shelf_life_hours} h. It will be allocated on the next dispatch run.`);
      load();
    } catch (x) { setMsg((x as Error).message); }
  }
  async function showQr(code: string) {
    try { const d = await api(`/shipments/${code}`); setQrFor({ code, payload: d.qr_payload }); } catch (x) { setMsg((x as Error).message); }
  }

  return (
    <>
      <MobileHeader role="DONOR" site={`${site?.code ?? donorId} · ${site?.label ?? ''}`.toUpperCase()} />
      <div className="p-4">
        {lot && (
          <section className="border border-ink bg-white p-4">
            <div className="kicker">LOT IN THIS RUN</div>
            <div className="text-lg font-semibold mt-1">{lot.category_label} · {lot.quantity_kg} kg</div>
            <div className="text-[13px] text-ink2">prepared {lot.prepared_hours_ago ?? '—'} h ago · {lot.ambient_temp_c ?? '—'} °C · {lot.storage_type?.toLowerCase()}</div>
            <div className="mt-2 flex justify-between items-baseline"><span className="text-[13px]">Estimated shelf life</span><span className="mono text-2xl">{lot.shelf_life_hours} h</span></div>
          </section>
        )}
        <div role="tablist" className="seg w-full mt-4 [&>button]:flex-1 [&>button]:justify-center">
          <button role="tab" aria-selected={tab === 'pickups'} onClick={() => setTab('pickups')}>Pickups</button>
          <button role="tab" aria-selected={tab === 'post'} onClick={() => setTab('post')}>Post surplus</button>
        </div>
        {tab === 'pickups' ? (
          <div role="tabpanel" className="mt-3">
            {(live ? ships : recShips).length === 0 && <p className="cap">No pickups for this site in the current run.</p>}
            <ul>
              {live ? ships.map((s) => (
                <li key={s.code} className="py-3 border-b border-rule2">
                  <div className="flex justify-between"><span className="mono text-[13px]">{s.code}</span><StatusTag s={s.status} /></div>
                  <div className="text-[14px]">→ {siteById(s.ngo_id)?.label ?? s.ngo_id} · <span className="mono">{s.quantity_kg} kg</span></div>
                  <div className="cap">{s.vehicle_id ? `${s.vehicle_id} picks up at T+${Math.round(s.planned_pickup_min ?? 0)}` : 'No safe route: keep for your own use or staff meals.'}</div>
                  {s.status === 'PLANNED' && <button className="btn btn-line mt-2" onClick={() => showQr(s.code)}>Show label QR</button>}
                </li>
              )) : recShips.map((s) => (
                <li key={s.code} className="py-3 border-b border-rule2">
                  <div className="flex justify-between"><span className="mono text-[13px]">{s.code}</span><StatusTag s={s.status} /></div>
                  <div className="text-[14px]">→ {s.ngo_label} · <span className="mono">{s.quantity_kg} kg</span></div>
                  <div className="cap">{s.vehicle_code ? `${s.vehicle_code} picks up at T+${Math.round(s.pickup_min ?? 0)}` : 'No safe route: keep for your own use or staff meals.'}</div>
                </li>
              ))}
            </ul>
            {qrFor && (
              <div className="mt-4 border border-ink bg-white p-4 text-center">
                <Qr text={qrFor.payload} size={200} label={`Label QR for ${qrFor.code}`} />
                <p className="mono text-[12px] mt-2 break-all">{qrFor.payload}</p>
                <p className="cap">Attach to the container. The driver scans it at pickup and drop.</p>
                <button className="btn btn-line mt-2" onClick={() => setQrFor(null)}>Close</button>
              </div>
            )}
            {session.mode === 'live' && mine.length > 0 && (
              <>
                <h2 className="font-semibold mt-5">My posted lots</h2>
                <ul>{mine.map((d) => <li key={d.id} className="py-2 border-b border-rule2 flex justify-between text-[14px]"><span>#{d.id} {d.food_category.replace('_', ' ')} · {d.quantity_kg} kg · {d.predicted_shelf_life_hours} h</span><StatusTag s={d.status} /></li>)}</ul>
              </>
            )}
          </div>
        ) : (
          <form role="tabpanel" onSubmit={post} className="mt-3 flex flex-col gap-3">
            <div className="field"><label htmlFor="cat">Food type</label>
              <select id="cat" value={form.food_category} onChange={(e) => setForm({ ...form, food_category: e.target.value })}>{CATS.map(([v, l]) => <option key={v} value={v}>{l}</option>)}</select></div>
            <div className="field"><label htmlFor="kg">Quantity, kg</label><input id="kg" type="number" min={0.5} step={0.5} required value={form.quantity_kg} onChange={(e) => setForm({ ...form, quantity_kg: Number(e.target.value) })} /></div>
            <div className="field"><label htmlFor="prep">Prepared, hours ago</label><input id="prep" type="number" min={0} step={0.5} value={form.prepared_hours_ago} onChange={(e) => setForm({ ...form, prepared_hours_ago: Number(e.target.value) })} /></div>
            <div className="field"><label htmlFor="temp">Ambient temperature, °C</label><input id="temp" type="number" value={form.ambient_temp_c} onChange={(e) => setForm({ ...form, ambient_temp_c: Number(e.target.value) })} /></div>
            <div className="field"><label htmlFor="store">Storage</label>
              <select id="store" value={form.storage_type} onChange={(e) => setForm({ ...form, storage_type: e.target.value })}>
                {['Insulated Container', 'Ambient Storage', 'Refrigerated', 'Frozen'].map((x) => <option key={x}>{x}</option>)}</select></div>
            <button className="btn btn-safe" type="submit">Post {form.quantity_kg} kg</button>
          </form>
        )}
        {msg && <p role="status" className="mt-3 tag tag-base !whitespace-normal !text-[12px]">{msg}</p>}
      </div>
    </>
  );
}
