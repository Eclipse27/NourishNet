'use client';
import { useCallback, useEffect, useState } from 'react';
import { useRun } from '@/components/RunProvider';
import { Loading, PageTitle } from '@/components/ui';
import { api } from '@/lib/client';
import { MODELS, SITES, fmt, fmtJ } from '@/lib/data';
import { ngoStats } from '@/lib/runStats';

function LiveRegistry() {
  const { session } = useRun();
  const [ngos, setNgos] = useState<any[]>([]);
  const [err, setErr] = useState('');
  const load = useCallback(() => { api('/ngos').then(setNgos).catch((e) => setErr(e.message)); }, []);
  useEffect(() => { if (session.mode === 'live') load(); }, [load, session.mode]);
  if (session.mode !== 'live') return null;
  async function patch(id: string, body: Record<string, unknown>) {
    setErr('');
    try { await api(`/ngos/${id}`, { method: 'PATCH', body: JSON.stringify(body) }); load(); } catch (e) { setErr((e as Error).message); }
  }
  return (
    <section className="bg-white border border-rule p-5 mt-6">
      <h2 className="font-semibold">Partner registry (database)</h2>
      <p className="text-[14px] text-ink2">Daily demand and active status feed the next live run. Changes are saved immediately.</p>
      {err && <p className="tag tag-urgent" role="alert">{err}</p>}
      <div className="overflow-x-auto mt-3"><table className="tbl min-w-[700px]">
        <thead><tr><th scope="col">NGO</th><th scope="col" className="r">p</th><th scope="col">Daily demand kg</th><th scope="col" className="r">Storage kg</th><th scope="col">Active</th></tr></thead>
        <tbody>{ngos.map((n) => (
          <tr key={n.id}><th scope="row"><span className="mono">{n.code}</span> {n.name}</th><td className="mono r">{n.vulnerability_weight}</td>
            <td><label className="sr-only" htmlFor={`dem-${n.id}`}>Daily demand for {n.name}</label>
              <input id={`dem-${n.id}`} type="number" min={0} defaultValue={n.daily_demand_kg} className="border border-[#9AA0A6] px-2 py-1 w-24 mono"
                onBlur={(e) => Number(e.target.value) !== n.daily_demand_kg && patch(n.id, { daily_demand_kg: Number(e.target.value) })} /></td>
            <td className="mono r">{n.storage_capacity_kg}</td>
            <td><input type="checkbox" className="w-4 h-4" checked={n.is_active} aria-label={`${n.name} active`} onChange={(e) => patch(n.id, { is_active: e.target.checked })} /></td></tr>
        ))}</tbody>
      </table></div>
    </section>
  );
}

export default function Partners() {
  const { view, loading } = useRun();
  if (loading || !view) return <Loading />;
  const stats = ngoStats(view.run);
  const ngoSites = SITES.filter((s) => s.type === 'recipient');
  const worst = [...stats].filter((s) => s.demand_kg > 0).sort((a, b) => a.delivered / a.demand_kg - b.delivered / b.demand_kg).slice(0, 2);
  return (
    <>
      <PageTitle title="Partners">Vulnerability weight and capacity come from the site table; demand and deliveries from this run.</PageTitle>
      <div className="bg-white border border-rule overflow-x-auto">
        <table className="tbl min-w-[860px]">
          <thead><tr><th scope="col">NGO</th><th scope="col">Zone</th><th scope="col" className="r">Vuln. p</th><th scope="col" className="r">Storage kg</th><th scope="col" className="r">Demand kg</th><th scope="col" className="r">Allocated</th><th scope="col" className="r">Delivered</th><th scope="col" className="r">Need met</th><th scope="col">Status</th></tr></thead>
          <tbody>{ngoSites.map((s) => {
            const n = stats.find((x) => x.ngo_id === s.node_id);
            return (
              <tr key={s.node_id}><th scope="row"><span className="mono">{s.code}</span> {s.label}</th><td>{s.zone}</td><td className="mono r">{s.priority_weight}</td><td className="mono r">{s.capacity_kg}</td>
                <td className="mono r">{n ? fmt(n.demand_kg, 0) : '—'}</td><td className="mono r">{n ? fmt(n.allocated) : '0.0'}</td><td className="mono r">{n ? fmt(n.delivered) : '0.0'}</td>
                <td className="mono r">{n && n.demand_kg ? `${Math.round((n.delivered / n.demand_kg) * 100)}%` : '—'}</td>
                <td>{n ? <span className="tag tag-safe">IN RUN</span> : <span className="tag tag-base">NOT IN RUN</span>}</td></tr>
            );
          })}</tbody>
        </table>
      </div>
      <div className="grid md:grid-cols-3 gap-4 mt-5">
        <div className="bg-white border border-rule p-4"><div className="kicker">FAIRNESS THIS CYCLE</div><div className="mono text-2xl mt-1">J {fmtJ(view.run.metrics.jains_fairness_index)}</div>
          <p className="text-[13px] text-ink2 mt-1">Allocation fairness relative to need. Delivery can differ: {worst.map((w) => `${w.code} received ${Math.round((w.delivered / w.demand_kg) * 100)}%`).join(', ')} of need, because the router held back {worst.reduce((a, w) => a + w.heldCount, 0)} of their drops.</p></div>
        <div className="bg-white border border-rule p-4"><div className="kicker">PROFILE CLUSTERS K = {MODELS.clustering.length}</div><p className="text-[13px] text-ink2 mt-1">From {MODELS.clustering.reduce((a, r) => a + r.total_centers, 0).toLocaleString()} UK food-bank profiles, silhouette {Number(MODELS.clustering[0].silhouette_score_metric).toFixed(2)}. Used to describe partner types, not to score them.</p></div>
        <div className="bg-white border border-rule p-4"><div className="kicker">PILOT NETWORK</div><p className="text-[13px] text-ink2 mt-1">The 8 seeded NGO sites carry generic labels from the research study. New NGOs join through sign-up and dispatcher approval (Users).</p></div>
      </div>
      <LiveRegistry />
    </>
  );
}
