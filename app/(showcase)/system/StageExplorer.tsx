'use client';
import { useState } from 'react';

const S = [
  { num: '01', name: 'Predict', out: '→ DonorPredictionResult', code: 'src/pipeline/prediction_service.py · src/models', desc: 'Estimates how many hours each lot stays safe from its category, storage, temperature and time since preparation (random forest trained on Arrhenius kinetics). Surplus and demand models are available but measured quantities take precedence.', schema: 'DonorPredictionResult {\n  donor_id, food_category,\n  effective_quantity_kg,\n  effective_shelf_life_hours,\n  shelf_life_source\n}' },
  { num: '02', name: 'Allocate', out: '→ AllocationRecord', code: 'src/allocation/engine.py', desc: 'PAPS 2.0 splits each lot across eligible NGOs in proportion to a weight that rewards priority and unmet need, and penalises long trips for food with little shelf life left. NGOs whose demand is already met are skipped.', schema: 'AllocationRecord {\n  donation_id, ngo_id,\n  allocated_kg,\n  priority_score_used,  # W_ij\n  safety_margin_hours\n}' },
  { num: '03', name: 'Route', out: '→ VehicleRoute', code: 'src/routing/engine.py', desc: 'PA-VRP inserts pickups and drops in falling order of urgency, rejecting any position where food on board would arrive inside its 60-minute buffer. Vehicle capacity is respected; the 8-hour shift can optionally be enforced here too.', schema: 'VehicleRoute {\n  vehicle_id,\n  stops[]: {node_id, arrival_time_min,\n            load_on_departure_kg},\n  total_duration_min\n}' },
  { num: '04', name: 'Verify', out: '→ IntegratedPipelineResult', code: 'src/pipeline/orchestrator.py', desc: 'Re-checks the finished plan: mass in equals mass out, every drop clears its margin, NGO storage and vehicle capacity hold, pickups precede drops, and every tour fits an 8-hour shift. A failing plan is flagged, not shipped.', schema: 'invariants_verified {\n  mass_conservation,\n  ngo_storage_capacity,\n  vehicle_capacity_limits,\n  driver_shift_duration_limits,\n  zero_modelled_perishability_violations\n}' },
];

export function StageExplorer() {
  const [i, setI] = useState(1);
  const sel = S[i];
  return (
    <>
      <div className="flex flex-col lg:flex-row items-stretch mt-11 gap-2 lg:gap-0">
        <div className="lg:flex-[1.1] border border-dashed border-base p-4 bg-white flex flex-col gap-2">
          <div className="kicker">INPUTS</div>
          <div className="text-sm leading-relaxed">Bakery sales (Green-AI Hub)<br />USDA FoodKeeper<br />Arrhenius decay (synthetic)<br />GiveFood NGO network<br />17 Chennai sites + OSRM</div>
        </div>
        {S.map((s, k) => (
          <div key={s.num} className="contents">
            <div className="mono hidden lg:flex items-center px-2.5 text-xl" aria-hidden="true">→</div>
            <button aria-pressed={k === i} onClick={() => setI(k)}
              className={`lg:flex-1 text-left flex flex-col gap-1.5 p-4 min-h-[110px] border border-ink transition-colors ${k === i ? 'bg-ink text-white' : 'bg-white hover:bg-well'}`}>
              <span className="mono text-[12px] opacity-75">{s.num}</span>
              <span className="text-lg font-semibold">{s.name}</span>
              <span className="mono text-[12px] opacity-80 mt-auto">{s.out}</span>
            </button>
          </div>
        ))}
        <div className="mono hidden lg:flex items-center px-2.5 text-xl" aria-hidden="true">→</div>
        <div className="lg:flex-[0.9] border border-dashed border-base p-4 bg-white flex flex-col gap-2">
          <div className="kicker">OUTPUTS</div>
          <div className="text-sm leading-relaxed">Dispatch plan<br />Driver routes<br />NGO notices<br />Custody chain</div>
        </div>
      </div>
      <div className="grid md:grid-cols-2 mt-4 border border-ink bg-white" aria-live="polite">
        <div className="p-6 md:border-r border-rule">
          <div className="kicker">{sel.num} · WHAT IT DOES</div>
          <h2 className="mt-2 mb-2.5 text-[26px] font-semibold">{sel.name}</h2>
          <p className="m-0 text-base leading-relaxed text-ink2">{sel.desc}</p>
          <div className="mono mt-4 text-[13px] text-safe">{sel.code}</div>
        </div>
        <div className="p-6 bg-[#FBFBF9]">
          <div className="kicker">OUTPUT RECORD</div>
          <pre className="mono mt-2.5 text-[13px] leading-[1.7] whitespace-pre-wrap">{sel.schema}</pre>
        </div>
      </div>
    </>
  );
}
