'use client';
import { useState } from 'react';
import { DIST_KM, PAPS, SITES } from '@/lib/data';
import { papsWeight } from '@/lib/paps';
import { RECORDED } from '@/lib/recorded';

const D = PAPS.defaults as Record<string, number>;
// Illustrative history so that gamma and beta have a visible effect (a single cycle has F = 0, S = 0).
const HISTORY: Record<string, [number, number]> = { REC_01: [0.25, 3], REC_02: [0.6, 1], REC_03: [0.3, 0], REC_04: [0.8, 0], REC_05: [0.5, 0], REC_07: [0.1, 2] };

export function WeightExplorer() {
  const lot = RECORDED.S1.lots.find((l) => l.donor_id === 'DON_05')!;
  const [g, setG] = useState(D.gamma), [b, setB] = useState(D.beta), [k, setK] = useState(D.kappa);
  const ngos = RECORDED.S1.ngos.map((n) => {
    const site = SITES.find((s) => s.node_id === n.ngo_id)!;
    const [F, S] = HISTORY[n.ngo_id] ?? [0, 0];
    const d = DIST_KM[lot.donor_id][n.ngo_id];
    return { ...n, p: site.priority_weight, F, S, d, ...papsWeight(site.priority_weight, F, S, d, lot.shelf_life_hours, { alpha: D.alpha, gamma: g, beta: b, kappa: k }) };
  });
  const tot = ngos.reduce((a, n) => a + n.w, 0) || 1;
  const slider = (id: string, label: string, v: number, set: (x: number) => void, max: number, step: number) => (
    <div>
      <div className="flex justify-between"><label htmlFor={id} className="text-sm font-medium">{label}</label><span className="mono text-sm">{v.toFixed(step < 0.1 ? 2 : 1)}</span></div>
      <input id={id} type="range" min={0} max={max} step={step} value={v} onChange={(e) => set(Number(e.target.value))} />
    </div>
  );
  return (
    <div className="grid lg:grid-cols-[320px_minmax(0,1fr)] gap-0 border border-ink bg-white mt-4">
      <div className="p-6 lg:border-r border-rule flex flex-col gap-5">
        {slider('g', 'Unmet-need exponent γ', g, setG, 4, 0.1)}
        {slider('b', 'Starvation boost β', b, setB, 3, 0.1)}
        {slider('k', 'Travel friction κ', k, setK, 2, 0.05)}
        <button className="btn btn-line" onClick={() => { setG(D.gamma); setB(D.beta); setK(D.kappa); }}>Reset to paper defaults</button>
        <p className="cap">Lot {lot.code}: {lot.quantity_kg} kg {lot.category_label.toLowerCase()}, {lot.shelf_life_hours} h shelf life (recorded run S1). Road km from the OSRM matrix; p from the site table.</p>
      </div>
      <div className="p-6 overflow-x-auto">
        <table className="tbl min-w-[560px]">
          <thead><tr><th scope="col">NGO</th><th scope="col" className="r">p</th><th scope="col" className="r">F</th><th scope="col" className="r">S</th><th scope="col" className="r">km</th><th scope="col">share</th><th scope="col" className="r">kg</th></tr></thead>
          <tbody>
            {ngos.map((n) => {
              const share = n.w / tot;
              return (
                <tr key={n.ngo_id}>
                  <th scope="row" className="!font-medium">{n.code} · {n.label}</th>
                  <td className="mono r">{n.p.toFixed(1)}</td><td className="mono r">{n.F.toFixed(2)}</td><td className="mono r">{n.S}</td><td className="mono r">{n.d.toFixed(1)}</td>
                  <td className="w-[30%]"><div className="h-4 bg-well"><div className="h-4 bg-safe transition-[width]" style={{ width: `${share * 100}%` }} /></div></td>
                  <td className="mono r">{(share * lot.quantity_kg).toFixed(1)}</td>
                </tr>
              );
            })}
          </tbody>
        </table>
        <p className="cap mt-3">Shares are the first proportional round only (before demand and storage caps and redistribution). F and S are illustrative history values, not from the recorded run, where every NGO starts at F = 0, S = 0.</p>
      </div>
    </div>
  );
}
