'use client';
import Link from 'next/link';
import { useState } from 'react';
import { useRun } from '@/components/RunProvider';
import { Kpi, Loading, PageTitle } from '@/components/ui';
import { PIPELINES, PIPELINE_LABEL, SCENARIO_NAMES, fmt, fmtJ, scenarioRow } from '@/lib/data';
import { INVARIANT_LABELS } from '@/lib/runStats';

function RunPanel() {
  const { session, runPipeline, apiOnline } = useRun();
  const [source, setSource] = useState('open');
  const [shift, setShift] = useState(true);
  const [minDrop, setMinDrop] = useState(false);
  const [busy, setBusy] = useState(false);
  const [msg, setMsg] = useState<{ ok: boolean; text: string } | null>(null);
  if (session.mode !== 'live') {
    return <p className="text-[14px] text-ink2">Read-only recorded session. <Link href="/signin" className="underline">Sign in to the live API</Link> to run the pipeline.</p>;
  }
  async function go(e: React.FormEvent) {
    e.preventDefault();
    setBusy(true); setMsg(null);
    const body: Record<string, unknown> = source === 'open' ? { use_open_donations: true } : { scenario_id: Number(source) };
    body.options = { enforce_shift_in_insertion: shift, enforce_min_drop: minDrop };
    const t0 = performance.now();
    try {
      const v = await runPipeline(body);
      setMsg({ ok: true, text: `Run #${v.runId}: pipeline ${v.runtimeSeconds?.toFixed(2)} s on the server, ${((performance.now() - t0) / 1000).toFixed(2)} s round trip. Status ${v.run.status}.` });
    } catch (err) {
      setMsg({ ok: false, text: (err as Error).message });
    } finally { setBusy(false); }
  }
  return (
    <form onSubmit={go} className="flex flex-col gap-3">
      <div className="field"><label htmlFor="src">Input</label>
        <select id="src" value={source} onChange={(e) => setSource(e.target.value)}>
          <option value="open">Open donations in the database (live cycle)</option>
          {Array.from({ length: 10 }, (_, i) => <option key={i} value={i + 1}>Scenario {i + 1}{i === 9 ? ' · invalid input (expects validation error)' : ''}</option>)}
        </select></div>
      <label className="flex items-start gap-2 text-[14px]"><input type="checkbox" className="mt-1 w-4 h-4" checked={shift} onChange={(e) => setShift(e.target.checked)} />
        <span>Enforce the 8-hour shift during route insertion <span className="cap block">Research flag, off in the audited runs.</span></span></label>
      <label className="flex items-start gap-2 text-[14px]"><input type="checkbox" className="mt-1 w-4 h-4" checked={minDrop} onChange={(e) => setMinDrop(e.target.checked)} />
        <span>Apply 5 kg minimum drop size <span className="cap block">Research flag, off in the audited runs.</span></span></label>
      <button className="btn btn-safe" disabled={busy || apiOnline === false}>{busy ? 'Running pipeline…' : 'Run pipeline'}</button>
      {msg && <p role="status" className={`tag ${msg.ok ? 'tag-safe' : 'tag-urgent'} !whitespace-normal !text-[12px]`}>{msg.text}</p>}
    </form>
  );
}

export default function Overview() {
  const { view, loading } = useRun();
  if (loading || !view) return <Loading />;
  const r = view.run, m = r.metrics;
  const audited = SCENARIO_NAMES[r.scenario_id] && r.scenario_id.startsWith('SCENARIO_') ? r.scenario_id : null;
  const pSafe = m.total_allocated_kg ? (m.shipment_safe_delivered_kg / m.total_allocated_kg) * 100 : 0;
  const pExp = m.total_allocated_kg ? (m.expired_delivered_kg / m.total_allocated_kg) * 100 : 0;
  return (
    <>
      <PageTitle title={SCENARIO_NAMES[r.scenario_id] ?? r.scenario_id}>{r.scenario_description}</PageTitle>
      <div className="grid grid-cols-2 lg:grid-cols-3 xl:grid-cols-6 gap-3">
        <Kpi k="SUPPLY" v={`${fmt(m.total_supply_kg)} kg`} d={`demand ${fmt(m.total_demand_kg)} kg`} />
        <Kpi k="ALLOCATED" v={`${fmt(m.total_allocated_kg)} kg`} d={`${m.total_shipments_count} shipments`} />
        <Kpi k="DELIVERED SAFE" v={`${fmt(m.shipment_safe_delivered_kg)} kg`} tone="safe" d={`${m.safe_shipments_count} shipments, ${fmt(m.expired_delivered_kg)} kg past margin`} />
        <Kpi k="HELD BACK" v={`${fmt(m.unserved_allocated_kg)} kg`} tone={m.unserved_allocated_kg > 0 ? 'urgent' : undefined} d={`${m.unserved_shipments_count} shipments, no safe route`} />
        <Kpi k="FAIRNESS" v={`J ${fmtJ(m.jains_fairness_index)}`} d={`Gini ${fmtJ(m.gini_coefficient)}`} />
        <Kpi k="LONGEST TOUR" v={`${Math.round(m.max_individual_vehicle_duration_min)} min`} tone={m.max_individual_vehicle_duration_min > 480 ? 'urgent' : undefined} d={`limit 480 · ${fmt(m.total_route_distance_km)} km total`} />
      </div>
      <div className="grid lg:grid-cols-[minmax(0,1.4fr)_minmax(0,1fr)] gap-5 mt-5">
        <section className="bg-white border border-rule p-5">
          <h2 className="font-semibold">Where the allocated food went</h2>
          <div className="flex h-8 mt-3 bg-well" role="img" aria-label={`${pSafe.toFixed(1)}% delivered safely, ${pExp.toFixed(1)}% past margin, ${(100 - pSafe - pExp).toFixed(1)}% held back`}>
            <div className="bg-safe" style={{ width: `${pSafe}%` }} /><div className="bg-urgent" style={{ width: `${pExp}%` }} />
            <div className="flex-1" style={{ background: 'repeating-linear-gradient(135deg,#8A9096 0 2px,#E9EAE5 2px 7px)' }} />
          </div>
          <div className="mono text-[13px] mt-2 flex flex-wrap gap-4"><span className="text-safe">{pSafe.toFixed(1)}% delivered with ≥ 60 min margin</span><span className="text-muted">{(100 - pSafe - pExp).toFixed(1)}% held back</span></div>
          <h2 className="font-semibold mt-6">Verify stage</h2>
          <ul className="mt-2 grid sm:grid-cols-2 gap-x-6">
            {Object.entries(r.invariants).map(([k, ok]) => (
              <li key={k} className="flex justify-between py-2 border-b border-rule2 text-[14px]"><span>{INVARIANT_LABELS[k] ?? k}</span><span className={`tag ${ok ? 'tag-safe' : 'tag-urgent'}`}>{ok ? 'PASS' : 'FAIL'}</span></li>
            ))}
          </ul>
          {r.warnings.length > 0 && <ul className="mt-3 text-[13px] text-urgenttext list-disc pl-5">{r.warnings.map((w) => <li key={w}>{w}</li>)}</ul>}
          {audited && (
            <>
              <h2 className="font-semibold mt-6">Same scenario, simple rules (audited CSV)</h2>
              <div className="overflow-x-auto"><table className="tbl mt-2">
                <thead><tr><th scope="col">Pipeline</th><th scope="col" className="r">Safe kg</th><th scope="col" className="r">Past margin kg</th><th scope="col" className="r">J</th></tr></thead>
                <tbody>{PIPELINES.map((p) => { const x = scenarioRow(audited, p); return (
                  <tr key={p}><th scope="row" className={p === PIPELINES[0] ? '!font-semibold' : ''}>{PIPELINE_LABEL[p]}</th><td className="mono r">{fmt(x.shipment_safe_delivered_kg)}</td><td className="mono r">{fmt(x.expired_delivered_kg)}</td><td className="mono r">{fmtJ(x.jains_fairness_index)}</td></tr>
                ); })}</tbody>
              </table></div>
              <Link href="/results" className="cap underline">Full comparison →</Link>
            </>
          )}
        </section>
        <section className="bg-white border border-rule p-5">
          <h2 className="font-semibold mb-3">Run the pipeline</h2>
          <RunPanel />
          <div className="mt-6 pt-4 border-t border-rule2">
            <h2 className="font-semibold">This run</h2>
            <dl className="mono text-[13px] grid grid-cols-[130px_1fr] gap-y-1.5 mt-2">
              <dt className="text-faint">pipeline id</dt><dd className="m-0 break-all">{r.pipeline_id}</dd>
              <dt className="text-faint">status</dt><dd className="m-0">{r.status}</dd>
              <dt className="text-faint">vans used</dt><dd className="m-0">{m.total_vehicles_deployed} of {r.vehicles.length}</dd>
              <dt className="text-faint">runtime</dt><dd className="m-0">{view.runtimeSeconds !== undefined ? `${view.runtimeSeconds.toFixed(3)} s (measured)` : 'recorded run · not timed'}</dd>
            </dl>
          </div>
        </section>
      </div>
    </>
  );
}
