'use client';
import { useState } from 'react';
import { PIPELINES, PIPELINE_LABEL, SCENARIO_IDS, SCENARIO_NAMES, fmt, scenarioRow } from '@/lib/data';

const HATCH = 'repeating-linear-gradient(135deg,#8A9096 0 2px,#E9EAE5 2px 7px)';

export function ScenarioBars() {
  const [i, setI] = useState(0);
  const sid = SCENARIO_IDS[i];
  const rows = PIPELINES.map((p) => scenarioRow(sid, p));
  const max = Math.max(...rows.map((r) => r.allocated_kg));
  return (
    <>
      <div role="tablist" aria-label="Scenario" className="seg mt-4">
        {SCENARIO_IDS.map((s, k) => <button key={s} role="tab" aria-selected={k === i} onClick={() => setI(k)}>S{k + 1}</button>)}
      </div>
      <div className="flex flex-wrap items-baseline justify-between gap-3 mt-5">
        <h3 className="text-xl font-semibold">S{i + 1} · {SCENARIO_NAMES[sid]}</h3>
        <span className="mono text-[13px] text-muted">supply {fmt(rows[0].total_supply_kg)} kg · demand {fmt(rows[0].total_demand_kg)} kg</span>
      </div>
      <div className="flex flex-wrap gap-4 mt-3 text-[13px]">
        <span className="flex items-center gap-1.5"><i className="w-3 h-3 bg-safe inline-block" />Safe, whole plan passes check</span>
        <span className="flex items-center gap-1.5"><i className="w-3 h-3 bg-[#8FC7C0] inline-block" />Safe shipment, plan fails check</span>
        <span className="flex items-center gap-1.5"><i className="w-3 h-3 bg-urgent inline-block" />Arrived past margin</span>
        <span className="flex items-center gap-1.5"><i className="w-3 h-3 inline-block" style={{ background: HATCH }} />Held back</span>
      </div>
      <div className="flex flex-col gap-5 mt-6" role="tabpanel">
        {rows.map((r) => {
          const segs = [
            { v: r.shipment_safe_delivered_kg, c: r.plan_compliant ? '#0F766E' : '#8FC7C0' },
            { v: r.expired_delivered_kg, c: '#E8590C' },
            { v: r.unserved_allocated_kg, c: HATCH },
          ];
          return (
            <div key={r.pipeline}>
              <div className="flex flex-wrap justify-between gap-2 text-[14px]">
                <span className={r.pipeline === PIPELINES[0] ? 'font-semibold' : ''}>{PIPELINE_LABEL[r.pipeline]}</span>
                <span className="mono text-[13px] text-muted">J {Number(r.jains_fairness_index).toFixed(4)} · longest tour {Math.round(r.max_vehicle_tour_min)} min · {fmt(r.shipment_safe_delivered_kg)} kg safe · {r.plan_compliant ? 'plan passes' : 'plan fails'}</span>
              </div>
              <div className="flex h-7 bg-well mt-1.5" role="img"
                aria-label={`${PIPELINE_LABEL[r.pipeline]}: ${fmt(r.shipment_safe_delivered_kg)} kg safe, ${fmt(r.expired_delivered_kg)} kg past margin, ${fmt(r.unserved_allocated_kg)} kg held back`}>
                {segs.map((s, k) => <div key={k} style={{ width: `${(s.v / max) * 100}%`, background: s.c }} />)}
              </div>
            </div>
          );
        })}
      </div>
      <p className="cap mt-4">Source: results/phase_d/csv/phase_d_scenario_comparison.csv · bar length = kg out of the largest allocation in this scenario.</p>
    </>
  );
}
