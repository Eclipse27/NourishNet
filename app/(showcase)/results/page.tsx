import type { Metadata } from 'next';
import { PageHead, Sec } from '@/components/Fig';
import { PHASE_D, PIPELINES, PIPELINE_LABEL, V2, fmt, fmtJ, summaryFor } from '@/lib/data';
import { ScenarioBars } from './ScenarioBars';
import { V2Section } from './V2Section';

export const metadata: Metadata = { title: 'Results' };
const REPO = 'https://github.com/Eclipse27/nourishnet/blob/main/';

export default function ResultsPage() {
  const ours = summaryFor(PIPELINES[0]);
  const base = PIPELINES.slice(1).map(summaryFor);
  const bestBase = Math.max(...base.map((b) => b.plan_level_safe_delivered_kg));
  const prop = summaryFor(PIPELINES[3]);
  const ar = V2.allocator_router_summary;
  return (
    <>
      <PageHead sec="§ 06 Results · Phase D end-to-end" title="Nine scenarios. Food delivered safely, food that arrived spoiled, and food we chose not to send.">
        <div className="grid sm:grid-cols-2 lg:grid-cols-4 mt-10 border-t border-ink">
          {[
            ['SAFE KG · ALL 9 · OURS', fmt(ours.plan_level_safe_delivered_kg), `vs ${fmt(bestBase, 0)} for the best baseline`],
            ['ARRIVED PAST MARGIN · OURS', `${fmt(ours.expired_delivered_kg, 0)} kg`, `baselines: ${base.map((b) => fmt(b.expired_delivered_kg)).join(', ')} kg`],
            ['HELD BACK · OURS', `${fmt(ours.unserved_allocated_kg)} kg`, 'allocated, but no safe route existed'],
            ['MEAN JAIN FAIRNESS', fmtJ(ours.jains_fairness_index), `proportional reaches ${Number(prop.jains_fairness_index).toFixed(4)}`],
          ].map(([k, v, d]) => (
            <div key={k} className="py-5 pr-5 border-b border-rule"><div className="kicker">{k}</div><div className="mono text-[36px] font-medium mt-1">{v}</div><div className="text-sm text-ink2">{d}</div></div>
          ))}
        </div>
        <p className="cap mt-3">Plan-level safe: every stop of the route plan passes a<sub>k</sub> + s<sub>k</sub> + 60 ≤ RSL<sub>k</sub>. Source: phase_d_summary_metrics.csv</p>
      </PageHead>
      <section className="max-w-page mx-auto px-4 md:px-10 py-14">
        <Sec>§ 06.1 Scenario by scenario</Sec>
        <ScenarioBars />
      </section>
      <section className="border-t border-rule bg-white">
        <div className="max-w-page mx-auto px-4 md:px-10 py-14 grid lg:grid-cols-2 gap-14">
          <div>
            <Sec>§ 06.2 Which part does the work? · allocator × PA-VRP</Sec>
            {ar ? (
              <>
                <div className="overflow-x-auto mt-4"><table className="tbl min-w-[420px]">
                  <thead><tr><th scope="col">Allocator + PA-VRP</th><th scope="col" className="r">Safe kg</th><th scope="col" className="r">Past margin</th><th scope="col" className="r">Mean Jain</th></tr></thead>
                  <tbody>{ar.map((r) => (
                    <tr key={r.allocator}><th scope="row" className={r.allocator === 'PAPS 2.0' ? '!font-semibold' : ''}>{r.allocator}</th>
                      <td className="mono r">{fmt(r.shipment_safe_delivered_kg)}</td><td className="mono r">{fmt(r.expired_delivered_kg)}</td><td className="mono r">{Number(r.jains_fairness_mean).toFixed(4)}</td></tr>
                  ))}</tbody>
                </table></div>
                <p className="text-[15px] leading-relaxed text-ink2 mt-4">Honest reading: the safety comes from the router. Any allocator paired with PA-VRP delivers nothing past margin. PAPS 2.0 trades some volume for spreading food across NGOs.</p>
                <div className="cap">New experiment (this branch). Source: results/v2/allocator_router/allocator_router_summary.csv</div>
              </>
            ) : <p className="cap mt-4">Run scripts/run_allocator_router_matrix.py to produce this table.</p>}
          </div>
          <div>
            <Sec>§ 06.3 The evidence</Sec>
            <ul className="mt-4 border-t border-ink">
              {[
                ['results/phase_d/csv/phase_d_scenario_comparison.csv', `${PHASE_D.scenario_comparison.length} rows`],
                ['results/phase_d/csv/phase_d_summary_metrics.csv', `${PHASE_D.summary.length} rows`],
                ['results/phase_c/csv/phase_c_scenario_comparison.csv', 'routing'],
                ['results/paps2_validation/paps2_ablation_results.csv', 'ablation'],
                ['results/csv/final_ml_verification_matrix.csv', 'models'],
              ].map(([p, n]) => (
                <li key={p} className="flex justify-between gap-3 py-3 border-b border-rule"><a className="mono text-[13px] break-all" href={REPO + p}>{p}</a><span className="cap">{n}</span></li>
              ))}
            </ul>
            <p className="text-[15px] text-ink2 mt-4">Every number on this site is read from these files by scripts/export_frontend_data.py, which also re-runs scenarios 1–9 and refuses to export if they do not reproduce. {PIPELINES.map((p) => PIPELINE_LABEL[p]).length} pipelines compared.</p>
          </div>
        </div>
      </section>
      <V2Section />
    </>
  );
}
