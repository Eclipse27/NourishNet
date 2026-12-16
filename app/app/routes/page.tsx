'use client';
import { useMemo, useState } from 'react';
import { useRun } from '@/components/RunProvider';
import { RouteTimeline } from '@/components/RouteTimeline';
import SiteMap, { ROUTE_COLORS } from '@/components/SiteMap';
import { Loading, PageTitle } from '@/components/ui';
import { SITES, fmt } from '@/lib/data';
import type { Site } from '@/lib/types';

export default function Routes() {
  const { view, loading } = useRun();
  const [i, setI] = useState(0);
  const [road, setRoad] = useState(false);
  const [geo, setGeo] = useState('straight');
  const run = view?.run;
  const sites = useMemo<Site[]>(() => {
    if (!run) return SITES;
    const ids = new Set(run.routes.flatMap((r) => r.stops.map((s) => s.node_id.split('#')[0])));
    run.lots.forEach((l) => ids.add(l.donor_id.split('#')[0]));
    run.ngos.forEach((n) => ids.add(n.ngo_id));
    const known = SITES.filter((s) => ids.has(s.node_id));
    // sites registered through the API (not in the research table)
    const extra: Site[] = run.ngos.filter((n) => !SITES.some((s) => s.node_id === n.ngo_id) && n.lat !== null)
      .map((n) => ({ node_id: n.ngo_id, code: n.code, label: n.label, type: 'recipient', lat: n.lat!, lon: n.lon!, capacity_kg: n.storage_capacity_kg, priority_weight: n.vulnerability_weight ?? 1, zone: '' }));
    return [...known, ...extra];
  }, [run]);
  if (loading || !view || !run) return <Loading />;
  const routes = run.routes;
  const cur = routes[Math.min(i, routes.length - 1)];
  const veh = cur && run.vehicles.find((v) => v.vehicle_id === cur.vehicle_id);
  const served = run.shipments.filter((s) => s.status !== 'HELD_BACK').length;
  return (
    <>
      <PageTitle title="Routes">{routes.length} vans, {served} drops planned, {run.shipments.length - served} held back. Every delivery clears the {run.safety_buffer_min}-min buffer.</PageTitle>
      <div className="grid 2xl:grid-cols-[minmax(0,1fr)_minmax(0,1fr)] gap-5">
        <div>
          <SiteMap sites={sites} routes={routes} activeVehicle={cur?.vehicle_id} roadGeometry={road} onGeometryStatus={setGeo} height={520} />
          <div className="flex flex-wrap items-center gap-4 mt-2">
            <label className="flex items-center gap-2 text-[13px]"><input type="checkbox" checked={road} onChange={(e) => setRoad(e.target.checked)} className="w-4 h-4" />Road geometry from public OSRM demo server</label>
            <span className="cap">{geo === 'loading' ? 'fetching road geometry…' : geo === 'road' ? 'road geometry shown' : geo === 'failed' ? 'OSRM unreachable: straight segments' : geo === 'partial' ? 'some routes fell back to straight segments' : 'dashed = straight segments between stops'}</span>
          </div>
          <p className="cap mt-1">Distances and times in the plan come from the precomputed OSRM matrix (results/phase_c/matrices), not from the drawn line.</p>
        </div>
        <section className="bg-white border border-rule">
          <div role="tablist" aria-label="Vehicle" className="flex flex-wrap border-b border-ink">
            {routes.map((r, k) => (
              <button key={r.vehicle_id} role="tab" aria-selected={k === i} onClick={() => setI(k)}
                className={`px-4 min-h-[44px] mono text-[14px] flex items-center gap-2 border-r border-rule ${k === i ? 'bg-ink text-white' : ''}`}>
                <i className="w-2.5 h-2.5 inline-block" style={{ background: ROUTE_COLORS[k % ROUTE_COLORS.length] }} />{r.code}
              </button>
            ))}
          </div>
          {cur ? (
            <div className="p-4" role="tabpanel">
              <div className="grid grid-cols-3 gap-3 mono text-[13px]">
                <div><div className="text-faint">DISTANCE</div><div className="text-lg">{fmt(cur.distance_km)} km</div></div>
                <div><div className="text-faint">TOUR</div><div className="text-lg">{Math.round(cur.duration_min)} min</div></div>
                <div><div className="text-faint">SHIFT LEFT</div><div className={`text-lg ${veh && veh.max_shift_hours * 60 - cur.duration_min < 0 ? 'text-urgenttext' : ''}`}>{veh ? Math.round(veh.max_shift_hours * 60 - cur.duration_min) : '—'} min</div></div>
              </div>
              <div className="overflow-x-auto mt-3"><RouteTimeline route={cur} run={run} /></div>
              <p className="cap mt-2">Spare = shelf-life deadline − handover (arrival + 15 min) − {run.safety_buffer_min} min. Bar scale 0–240 min; orange under 30 min.</p>
            </div>
          ) : <p className="p-4">No routes in this run.</p>}
        </section>
      </div>
    </>
  );
}
