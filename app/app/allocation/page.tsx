'use client';
import { useState } from 'react';
import { useRun } from '@/components/RunProvider';
import { Loading, PageTitle } from '@/components/ui';
import { fmt, fmtJ } from '@/lib/data';
import { ngoStats } from '@/lib/runStats';

export default function AllocationMatrix() {
  const { view, loading } = useRun();
  const [cell, setCell] = useState<[string, string] | null>(null);
  if (loading || !view) return <Loading />;
  const r = view.run;
  const ngos = ngoStats(r).filter((n) => n.allocated > 0 || n.demand_kg > 0);
  const lots = r.lots;
  const maxKg = Math.max(1, ...r.allocations.map((a) => a.allocated_kg));
  const sel = cell ? r.allocations.find((a) => a.donor_id === cell[0] && a.ngo_id === cell[1]) : null;
  const selShip = cell ? r.shipments.find((s) => s.donor_id === cell[0] && s.ngo_id === cell[1]) : null;
  return (
    <>
      <PageTitle title="Allocation plan">
        {r.allocations.length} drops from {lots.length} lots to {new Set(r.allocations.map((a) => a.ngo_id)).size} NGOs. Jain fairness {fmtJ(r.metrics.jains_fairness_index)}. {fmt(r.metrics.total_allocated_kg)} of {fmt(r.metrics.total_supply_kg)} kg allocated. Select a cell to see why.
      </PageTitle>
      <div className="grid xl:grid-cols-[minmax(0,1.6fr)_minmax(0,1fr)] gap-5">
        <div className="bg-white border border-rule overflow-x-auto p-3">
          <table className="tbl min-w-[720px]">
            <thead><tr><th scope="col">Lot · shelf life</th>{ngos.map((n) => <th key={n.ngo_id} scope="col" className="!text-center" title={n.label}>{n.code}</th>)}<th scope="col" className="r">kg</th></tr></thead>
            <tbody>
              {lots.map((l) => (
                <tr key={l.donor_id}>
                  <th scope="row"><span className="mono">{l.code}</span> · <span className="mono">{l.shelf_life_hours.toFixed(2)} h</span><div className="text-[12px] text-muted font-normal">{l.label}</div></th>
                  {ngos.map((n) => {
                    const a = r.allocations.find((x) => x.donor_id === l.donor_id && x.ngo_id === n.ngo_id);
                    const s = r.shipments.find((x) => x.donor_id === l.donor_id && x.ngo_id === n.ngo_id);
                    if (!a) return <td key={n.ngo_id} className="!text-center text-faint">·</td>;
                    const held = s?.status === 'HELD_BACK';
                    const on = cell?.[0] === l.donor_id && cell?.[1] === n.ngo_id;
                    return (
                      <td key={n.ngo_id} className="!p-1">
                        <button onClick={() => setCell([l.donor_id, n.ngo_id])} aria-pressed={on}
                          aria-label={`${l.code} to ${n.code}: ${a.allocated_kg} kg${held ? ', held back by router' : ''}`}
                          className={`w-full mono text-[12px] py-2 ${on ? 'outline outline-2 outline-ink' : ''}`}
                          style={{ background: held ? `repeating-linear-gradient(135deg,#E8590C33 0 2px,#fff 2px 6px)` : `rgba(15,118,110,${0.15 + 0.7 * (a.allocated_kg / maxKg)})`, color: !held && a.allocated_kg / maxKg > 0.5 ? '#fff' : '#111418' }}>
                          {a.allocated_kg.toFixed(1)}
                        </button>
                      </td>
                    );
                  })}
                  <td className="mono r">{fmt(l.quantity_kg)}</td>
                </tr>
              ))}
              <tr><th scope="row" className="kicker">RECEIVED / DEMAND</th>{ngos.map((n) => <td key={n.ngo_id} className="mono !text-center text-[12px]">{n.delivered.toFixed(0)}<span className="text-faint">/{n.demand_kg.toFixed(0)}</span></td>)}<td /></tr>
            </tbody>
          </table>
          <p className="cap mt-2">Shade = kg allocated. Hatched orange = allocated, but held back by the router (no safe tour).</p>
        </div>
        <section className="bg-white border border-ink p-5" aria-live="polite">
          {sel ? (
            <>
              <div className="kicker">{sel.donor_code} → {sel.ngo_code}{selShip ? ` · ${selShip.code}` : ''}</div>
              <h2 className="text-xl font-semibold mt-1">{sel.ngo_label}</h2>
              <div className="mono text-[32px] mt-2">{sel.allocated_kg} kg</div>
              <dl className="grid grid-cols-[170px_1fr] gap-y-2 mt-3 text-[14px]">
                <dt className="text-muted">PAPS weight W</dt><dd className="m-0 mono">{sel.weight}</dd>
                <dt className="text-muted">Fairness debt credit</dt><dd className="m-0 mono">{sel.fairness_debt_credit}</dd>
                <dt className="text-muted">Road distance</dt><dd className="m-0 mono">{sel.distance_km} km</dd>
                <dt className="text-muted">Shelf life at dispatch</dt><dd className="m-0 mono">{sel.shelf_life_hours} h</dd>
                <dt className="text-muted">Margin at allocation</dt><dd className="m-0 mono">{sel.margin_hours} h</dd>
                {selShip && <><dt className="text-muted">Router outcome</dt><dd className="m-0">{selShip.status === 'HELD_BACK' ? 'Held back: no tour keeps 60 min spare' : `${selShip.vehicle_code}, handover T+${Math.round((selShip.delivery_min ?? 0) + 15)}, ${Math.round(selShip.spare_after_buffer_min ?? 0)} min spare`}</dd></>}
              </dl>
              <p className="cap mt-4">{sel.explanation}</p>
            </>
          ) : <p className="text-ink2">Select a cell in the matrix.</p>}
          {r.rejections.length > 0 && (
            <div className="mt-6 pt-4 border-t border-rule2">
              <h3 className="font-semibold">{r.rejections.length} candidate drops rejected</h3>
              <ul className="text-[13px] mt-2">{r.rejections.slice(0, 12).map((x, k) => <li key={k} className="py-1"><span className="mono">{x.donor_code}→{x.ngo_code}</span> {x.rejection_reason.replace(/_/g, ' ').toLowerCase()}</li>)}</ul>
            </div>
          )}
        </section>
      </div>
    </>
  );
}
