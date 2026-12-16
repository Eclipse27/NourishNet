import { Sec } from '@/components/Fig';
import { PIPELINE_LABEL, V2, fmt } from '@/lib/data';

const sum = (rows: Record<string, any>[] | undefined, k: string) => (rows ?? []).reduce((a, r) => a + Number(r[k] || 0), 0);

export function V2Section() {
  const st = V2.stats_summary, wt = V2.stats_tests, ort = V2.ortools, scal = V2.scalability, md = V2.min_drop, sh = V2.shift_enforced;
  if (!st && !ort && !scal) return null;
  const p = (x: number) => (x < 0.001 ? x.toExponential(1) : x.toFixed(3));
  return (
    <section className="border-t border-rule">
      <div className="max-w-page mx-auto px-4 md:px-10 py-14">
        <Sec>§ 06.4 New experiments on this branch · results/v2 (audited results/ untouched)</Sec>
        {st && (
          <>
            <h3 className="mt-4 text-xl font-semibold">Multi-seed statistics · {st[0].seeds} seeded input perturbations × 9 scenarios</h3>
            <div className="overflow-x-auto mt-3"><table className="tbl min-w-[820px]">
              <thead><tr><th scope="col">Pipeline</th><th scope="col" className="r">Safe kg (mean, 95% CI)</th><th scope="col" className="r">Past margin kg</th><th scope="col" className="r">Held back kg</th><th scope="col" className="r">Mean Jain</th></tr></thead>
              <tbody>{st.map((r) => (
                <tr key={r.pipeline}><th scope="row" className={String(r.pipeline).startsWith('Proposed') ? '!font-semibold' : ''}>{PIPELINE_LABEL[r.pipeline] ?? r.pipeline}</th>
                  <td className="mono r">{fmt(r.safe_kg_mean)} <span className="text-faint">[{fmt(r.safe_kg_ci95_low)}, {fmt(r.safe_kg_ci95_high)}]</span></td>
                  <td className="mono r">{fmt(r.past_margin_kg_mean)} <span className="text-faint">[{fmt(r.past_margin_kg_ci95_low)}, {fmt(r.past_margin_kg_ci95_high)}]</span></td>
                  <td className="mono r">{fmt(r.held_kg_mean)}</td><td className="mono r">{Number(r.jain_mean).toFixed(4)}</td></tr>
              ))}</tbody>
            </table></div>
            {wt && (
              <p className="text-[15px] text-ink2 mt-3 max-w-[900px]">
                Paired Wilcoxon signed-rank tests (proposed vs baseline, paired by seed × scenario): past-margin kg differs from every baseline (p ≤ {p(Math.max(...wt.filter((r) => r.metric === 'expired_delivered_kg').map((r) => r.p_value)))}).
                Shipment-level safe kg vs priority-first + Clarke–Wright: p = {p(wt.find((r) => r.metric === 'shipment_safe_delivered_kg' && String(r.baseline).includes('HPF'))?.p_value ?? 1)}{(wt.find((r) => r.metric === 'shipment_safe_delivered_kg' && String(r.baseline).includes('HPF'))?.p_value ?? 1) >= 0.05 ? ', not significant' : ''}.
              </p>
            )}
            <p className="cap">Source: results/v2/stats/multiseed_summary.csv, wilcoxon_tests.csv · scripts/run_multiseed_stats.py</p>
          </>
        )}
        <div className="grid lg:grid-cols-2 gap-10 mt-10">
          {ort && (
            <div>
              <h3 className="text-xl font-semibold">PA-VRP vs OR-Tools on the same shipments</h3>
              <div className="overflow-x-auto mt-3"><table className="tbl">
                <thead><tr><th scope="col">Router</th><th scope="col" className="r">Safe kg (9 scen.)</th><th scope="col" className="r">Distance km</th><th scope="col" className="r">Runtime s</th></tr></thead>
                <tbody>
                  <tr><th scope="row" className="!font-semibold">PA-VRP</th><td className="mono r">{fmt(sum(ort, 'pavrp_served_kg'))}</td><td className="mono r">{fmt(sum(ort, 'pavrp_distance_km'))}</td><td className="mono r">{sum(ort, 'pavrp_runtime_sec').toFixed(2)}</td></tr>
                  <tr><th scope="row">OR-Tools PDPTW</th><td className="mono r">{fmt(sum(ort, 'ortools_float_replay_safe_kg'))}</td><td className="mono r">{fmt(sum(ort, 'ortools_distance_km'))}</td><td className="mono r">{sum(ort, 'ortools_runtime_sec').toFixed(0)}</td></tr>
                </tbody>
              </table></div>
              <p className="text-[15px] text-ink2 mt-3">Same 60-min buffer, same vans; OR-Tools also enforces the 480-min shift. Its plans were re-timed with exact OSRM durations: {sum(ort, 'ortools_float_replay_violations')} violations. PA-VRP is far faster but serves less.</p>
              <p className="cap">Source: results/v2/ortools/ortools_comparison.csv · 10 s limit per instance</p>
            </div>
          )}
          {scal && (
            <div>
              <h3 className="text-xl font-semibold">Runtime vs network size (synthetic)</h3>
              <div className="overflow-x-auto mt-3"><table className="tbl">
                <thead><tr><th scope="col" className="r">Sites</th><th scope="col" className="r">Shipments</th><th scope="col" className="r">Allocated / supply kg</th><th scope="col" className="r">PAPS s</th><th scope="col" className="r">PA-VRP s</th></tr></thead>
                <tbody>{Array.from(new Set(scal.map((r) => r.sites))).map((n) => {
                  const g = scal.filter((r) => r.sites === n);
                  const mean = (k: string) => g.reduce((a, r) => a + Number(r[k] || 0), 0) / g.length;
                  return <tr key={n}><td className="mono r">{n}</td><td className="mono r">{fmt(mean('shipments'), 0)}</td><td className="mono r">{fmt(mean('allocated_kg'), 0)} / {fmt(mean('supply_kg'), 0)}</td><td className="mono r">{mean('alloc_sec').toFixed(3)}</td><td className="mono r">{mean('routing_sec').toFixed(2)}</td></tr>;
                })}</tbody>
              </table></div>
              <p className="text-[15px] text-ink2 mt-3">Routing time grows with the number of shipments. At 250 sites PAPS allocates almost nothing (see Limitations L11), so that row is not a fair runtime point.</p>
              <p className="cap">Means of 3 seeds. Source: results/v2/scalability/scalability_runtime.csv</p>
            </div>
          )}
        </div>
        {(md || sh) && (
          <p className="text-[15px] text-ink2 mt-8 max-w-[900px]">
            Opt-in flags re-run on scenarios 1–9: applying the 5 kg minimum drop changes safe kg by {md ? `${sum(md, 'shipment_safe_delivered_kg_delta') >= 0 ? '+' : ''}${fmt(sum(md, 'shipment_safe_delivered_kg_delta'), 2)}` : '—'} kg and summed Jain by {md ? sum(md, 'jains_fairness_index_delta').toFixed(4) : '—'};
            enforcing the shift during insertion changes safe kg by {sh ? fmt(sum(sh, 'shipment_safe_delivered_kg_delta'), 2) : '—'} kg (every audited tour was already under 480 min).
            <span className="cap block mt-1">Source: results/v2/min_drop/min_drop_diff.csv, results/v2/shift_enforced/shift_enforced_diff.csv</span>
          </p>
        )}
      </div>
    </section>
  );
}
