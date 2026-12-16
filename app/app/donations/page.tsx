'use client';
import { useCallback, useEffect, useState } from 'react';
import { useRun } from '@/components/RunProvider';
import { Loading, PageTitle, StatusTag } from '@/components/ui';
import { api } from '@/lib/client';
import { fmt } from '@/lib/data';
import { lotStats } from '@/lib/runStats';

function OpenDonations() {
  const { session } = useRun();
  const [rows, setRows] = useState<any[] | null>(null);
  const [donors, setDonors] = useState<any[]>([]);
  const [err, setErr] = useState('');
  const [form, setForm] = useState({ donor_id: 'DON_01', food_category: 'Cooked_Meals', quantity_kg: 20, prepared_hours_ago: 1, ambient_temp_c: 30, storage_type: 'Insulated Container' });
  const load = useCallback(() => {
    api('/donations').then(setRows).catch((e) => setErr(e.message));
    api('/donors').then(setDonors).catch(() => {});
  }, []);
  useEffect(() => { if (session.mode === 'live') load(); }, [load, session.mode]);
  if (session.mode !== 'live') return null;
  async function post(e: React.FormEvent) {
    e.preventDefault(); setErr('');
    try { await api('/donations', { method: 'POST', body: JSON.stringify(form) }); load(); } catch (x) { setErr((x as Error).message); }
  }
  async function cancel(id: number) {
    try { await api(`/donations/${id}`, { method: 'DELETE' }); load(); } catch (x) { setErr((x as Error).message); }
  }
  return (
    <section className="bg-white border border-rule p-5 mt-6">
      <h2 className="font-semibold">Donations in the database</h2>
      <p className="text-[14px] text-ink2">Posting runs the Stage 1 shelf-life model immediately. OPEN donations are allocated on the next live run (Overview → Run pipeline).</p>
      {err && <p className="tag tag-urgent mt-2" role="alert">{err}</p>}
      <form onSubmit={post} className="grid sm:grid-cols-3 lg:grid-cols-7 gap-3 items-end mt-4">
        <div className="field lg:col-span-2"><label htmlFor="d-donor">Donor</label>
          <select id="d-donor" value={form.donor_id} onChange={(e) => setForm({ ...form, donor_id: e.target.value })}>
            {donors.filter((d) => d.is_active).map((d) => <option key={d.id} value={d.id}>{d.code} · {d.name}</option>)}</select></div>
        <div className="field"><label htmlFor="d-cat">Food</label>
          <select id="d-cat" value={form.food_category} onChange={(e) => setForm({ ...form, food_category: e.target.value })}>
            <option value="Cooked_Meals">Cooked meals</option><option value="Bakery_Pastry">Bakery</option><option value="Fresh_Produce">Fresh produce</option><option value="Dairy_Paneer">Dairy / paneer</option><option value="Packaged_Pantry">Packaged pantry</option></select></div>
        <div className="field"><label htmlFor="d-kg">kg</label><input id="d-kg" type="number" min={1} step={0.5} value={form.quantity_kg} onChange={(e) => setForm({ ...form, quantity_kg: Number(e.target.value) })} /></div>
        <div className="field"><label htmlFor="d-prep">Prepared h ago</label><input id="d-prep" type="number" min={0} step={0.5} value={form.prepared_hours_ago} onChange={(e) => setForm({ ...form, prepared_hours_ago: Number(e.target.value) })} /></div>
        <div className="field"><label htmlFor="d-temp">Ambient °C</label><input id="d-temp" type="number" step={1} value={form.ambient_temp_c} onChange={(e) => setForm({ ...form, ambient_temp_c: Number(e.target.value) })} /></div>
        <button className="btn btn-ink">Post lot</button>
      </form>
      <div className="overflow-x-auto mt-4">
        <table className="tbl min-w-[720px]">
          <thead><tr><th scope="col">#</th><th scope="col">Donor</th><th scope="col">Food</th><th scope="col" className="r">kg</th><th scope="col" className="r">Shelf life (model)</th><th scope="col">Status</th><th scope="col">Run</th><th scope="col"><span className="sr-only">Actions</span></th></tr></thead>
          <tbody>{(rows ?? []).map((d) => (
            <tr key={d.id}><td className="mono">{d.id}</td><td>{d.donor_id}</td><td>{d.food_category.replace('_', ' ')}</td><td className="mono r">{fmt(d.quantity_kg)}</td>
              <td className="mono r">{d.predicted_shelf_life_hours ? `${d.predicted_shelf_life_hours} h` : '—'}</td><td><StatusTag s={d.status} /></td><td className="mono">{d.run_id ?? '—'}</td>
              <td>{d.status === 'OPEN' && <button className="underline text-[13px]" onClick={() => cancel(d.id)}>Cancel</button>}</td></tr>
          ))}</tbody>
        </table>
        {rows && rows.length === 0 && <p className="cap mt-2">No donations yet.</p>}
      </div>
    </section>
  );
}

export default function Donations() {
  const { view, loading } = useRun();
  const [sel, setSel] = useState(0);
  if (loading || !view) return <Loading />;
  const lots = lotStats(view.run);
  const cur = lots[Math.min(sel, lots.length - 1)];
  const maxH = Math.max(8, ...lots.map((l) => l.shelf_life_hours));
  return (
    <>
      <PageTitle title="Donated lots">{lots.length} lots in this run. Shelf life is the Stage 1 estimate at dispatch (T+0).</PageTitle>
      <div className="grid lg:grid-cols-[minmax(0,1.5fr)_minmax(0,1fr)] gap-5">
        <div className="bg-white border border-rule overflow-x-auto">
          <table className="tbl min-w-[640px]">
            <thead><tr><th scope="col">Lot</th><th scope="col">Food</th><th scope="col" className="r">kg</th><th scope="col">Shelf life left</th><th scope="col" className="r">Delivered</th><th scope="col" className="r">Held</th></tr></thead>
            <tbody>{lots.map((l, k) => (
              <tr key={l.donor_id} className={k === sel ? 'bg-well' : ''}>
                <th scope="row"><button className="text-left underline-offset-2 hover:underline" aria-pressed={k === sel} onClick={() => setSel(k)}><span className="mono">{l.code}</span> {l.label}</button></th>
                <td>{l.category_label}</td><td className="mono r">{fmt(l.quantity_kg)}</td>
                <td className="min-w-[160px]"><div className="flex items-center gap-2"><div className="h-3 bg-well flex-1"><div className="h-3" style={{ width: `${(l.shelf_life_hours / maxH) * 100}%`, background: l.shelf_life_hours < 4 ? '#E8590C' : '#0F766E' }} /></div><span className="mono text-[13px]">{l.shelf_life_hours.toFixed(2)} h</span></div></td>
                <td className="mono r text-safe">{fmt(l.delivered)}</td><td className={`mono r ${l.held > 0 ? 'text-urgenttext' : ''}`}>{fmt(l.held)}</td>
              </tr>
            ))}</tbody>
          </table>
          <p className="cap px-3 pb-3">Orange: under 4 h; the 60-min buffer leaves little room for travel.</p>
        </div>
        {cur && (
          <section className="bg-white border border-ink p-5" aria-live="polite">
            <div className="kicker">{cur.code} · {cur.category_label.toUpperCase()}</div>
            <h2 className="text-xl font-semibold mt-1">{cur.label}</h2>
            <dl className="grid grid-cols-3 gap-3 mt-4 mono text-[13px]">
              <div><dt className="text-faint">PREPARED</dt><dd className="m-0">{cur.prepared_hours_ago ?? '—'} h ago</dd></div>
              <div><dt className="text-faint">AMBIENT</dt><dd className="m-0">{cur.ambient_temp_c ?? '—'} °C</dd></div>
              <div><dt className="text-faint">STORAGE</dt><dd className="m-0">{cur.storage_type ?? '—'}</dd></div>
            </dl>
            <div className="cap mt-2">Shelf-life source: {cur.shelf_life_source}</div>
            <h3 className="font-semibold mt-5">Split into {cur.ships.length} drops</h3>
            <ul className="mt-2">{cur.ships.map((s) => (
              <li key={s.code} className="flex justify-between gap-2 py-2 border-b border-rule2 text-[14px]">
                <span><span className="mono">{s.code}</span> → {s.ngo_code} {s.ngo_label}</span><span className="flex gap-2 items-center"><span className="mono">{s.quantity_kg.toFixed(2)} kg</span><StatusTag s={s.status} /></span>
              </li>
            ))}</ul>
            {cur.unallocated > 0.05 && <p className="cap mt-2">{fmt(cur.unallocated)} kg not allocated (no eligible NGO with remaining need).</p>}
          </section>
        )}
      </div>
      <OpenDonations />
    </>
  );
}
