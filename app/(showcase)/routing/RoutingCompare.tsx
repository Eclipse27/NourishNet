'use client';
import { useState } from 'react';
import { PHASE_C } from '@/lib/data';

export function RoutingCompare() {
  const ids = Array.from(new Set(PHASE_C.scenario_comparison.map((r) => r.scenario_id)));
  const [i, setI] = useState(0);
  const rows = PHASE_C.scenario_comparison.filter((r) => r.scenario_id === ids[i]);
  return (
    <>
      <div role="tablist" aria-label="Routing scenario" className="seg mt-4">
        {ids.map((id, k) => (
          <button key={id} role="tab" aria-selected={k === i} onClick={() => setI(k)}>S{k + 1}</button>
        ))}
      </div>
      <h3 className="mt-5 text-xl font-semibold">{rows[0]?.scenario_name}</h3>
      <div className="overflow-x-auto mt-3">
        <table className="tbl min-w-[760px]" role="tabpanel">
          <thead><tr><th scope="col">Router</th><th scope="col" className="r">Distance km</th><th scope="col" className="r">Time min</th><th scope="col" className="r">Vans</th><th scope="col" className="r">Delivered kg</th><th scope="col">Completion</th><th scope="col" className="r">Shelf-life violations</th></tr></thead>
          <tbody>
            {rows.map((r) => {
              const ours = String(r.algorithm).includes('PA-VRP');
              return (
                <tr key={r.algorithm}>
                  <th scope="row" className={ours ? '!font-semibold' : ''}>{r.algorithm}</th>
                  <td className="mono r">{Number(r.total_distance_km).toFixed(1)}</td><td className="mono r">{Math.round(r.total_duration_min)}</td>
                  <td className="mono r">{r.total_vehicles_used}</td><td className="mono r">{Number(r.total_delivered_kg).toFixed(0)}</td>
                  <td><div className="flex items-center gap-2"><div className="h-3 bg-well flex-1 min-w-[60px]"><div className="h-3 bg-ink" style={{ width: `${r.completion_rate_pct}%` }} /></div><span className="mono text-[13px]">{Number(r.completion_rate_pct).toFixed(1)}%</span></div></td>
                  <td className="r"><span className={`tag ${r.perishability_violations > 0 ? 'tag-urgent' : 'tag-safe'}`}>{r.perishability_violations}</span></td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </>
  );
}
