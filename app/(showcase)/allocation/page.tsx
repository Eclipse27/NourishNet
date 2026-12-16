import type { Metadata } from 'next';
import { Fig, PageHead, Sec } from '@/components/Fig';
import { PAPS } from '@/lib/data';
import { WeightExplorer } from './WeightExplorer';

export const metadata: Metadata = { title: 'Allocation' };

const ABL: Record<string, string> = {
  'Full_PAPS_2.0': 'Full PAPS 2.0', No_Historical_Debt_Credit: 'No unmet-need credit (γ)', Stateless_Single_Cycle_Only: 'Single cycle, no memory',
  No_Anti_Starvation_Boost: 'No starvation boost (β)', No_Perishability_Friction: 'No travel friction (κ)',
};

export default function AllocationPage() {
  const d = PAPS.defaults as Record<string, number | string>;
  const scarcity = PAPS.baseline_comparison.filter((r) => r.scenario === 'Scarcity_Regime');
  const full = PAPS.ablation.find((r) => r.configuration === 'Full_PAPS_2.0')!;
  const noBeta = PAPS.ablation.find((r) => r.configuration === 'No_Anti_Starvation_Boost')!;
  return (
    <>
      <PageHead sec="§ 04 Allocation · PAPS 2.0" title="Priority- and perishability-aware sharing.">
        <p className="mt-4 text-lg leading-relaxed text-ink2 max-w-[760px]">Each lot is split across eligible NGOs in proportion to a weight. NGOs whose demand is already met are skipped.</p>
        <Fig className="mt-8" caption={`Allocation weight. Defaults α = ${d.alpha}, γ = ${d.gamma}, β = ${d.beta}, κ = ${d.kappa}, ε = ${d.epsilon} (${d.source}).`} n="Eq. 1">
          <div className="bg-white border border-ink p-6 md:p-8">
            <div className="eq text-[22px] md:text-[30px] leading-relaxed overflow-x-auto whitespace-nowrap">
              W<sub>ij</sub> = p<sub>i</sub><sup>α</sup> · max(ε, 1 − F<sub>i</sub>)<sup>γ</sup> · (1 + β S<sub>i</sub>) · exp(−κ d<sub>ji</sub> / max(1, RSL<sub>j</sub>))
            </div>
            <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-5 mt-6 text-sm leading-relaxed">
              <div><div className="kicker">PRIORITY · p</div>Vulnerability weight of the people an NGO feeds (1.5–2.0 in our network).</div>
              <div><div className="kicker">UNMET NEED · γ</div>F is the share of its need already met. The less it has had, the more it gets.</div>
              <div><div className="kicker">STARVATION · β</div>S counts consecutive cycles with nothing; a boost so no one is skipped forever.</div>
              <div><div className="kicker">TRAVEL vs SHELF LIFE · κ</div>Far trips are penalised more when the food has little time left.</div>
            </div>
          </div>
        </Fig>
      </PageHead>
      <section className="max-w-page mx-auto px-4 md:px-10 py-16">
        <Sec>§ 04.1 Try it · real distances, illustrative history</Sec>
        <WeightExplorer />
      </section>
      <section className="border-t border-rule bg-white">
        <div className="max-w-page mx-auto px-4 md:px-10 py-16 grid lg:grid-cols-2 gap-14">
          <div>
            <Sec>§ 04.2 Against simple rules · scarcity regime</Sec>
            <div className="overflow-x-auto mt-4"><table className="tbl min-w-[420px]">
              <thead><tr><th scope="col">Rule</th><th scope="col" className="r">Jain</th><th scope="col" className="r">Starved</th><th scope="col" className="r">Expiry risk</th></tr></thead>
              <tbody>{scarcity.map((r) => (
                <tr key={r.algorithm}><th scope="row" className={String(r.algorithm).startsWith('PAPS') ? '!font-semibold' : ''}>{r.algorithm}</th>
                  <td className="mono r">{Number(r.jains_fairness_index).toFixed(3)}</td><td className="mono r">{r.starvation_rate_pct}%</td><td className="mono r">{r.expiry_risk_exposure_pct}%</td></tr>
              ))}</tbody>
            </table></div>
            <p className="text-[15px] leading-relaxed text-ink2 mt-4">PAPS starves no one and lowers expiry risk compared with pure proportional sharing, at some cost in fairness score.</p>
            <div className="cap">Source: results/csv/paps_2_baseline_comparison.csv</div>
          </div>
          <div>
            <Sec>§ 04.3 Ablation · remove one part at a time</Sec>
            <div className="grid grid-cols-[minmax(150px,220px)_minmax(0,1fr)_64px] gap-x-3.5 gap-y-3 items-center mt-5">
              {PAPS.ablation.map((r) => (
                <div key={r.configuration} className="contents">
                  <span className={`text-sm ${r.configuration === 'Full_PAPS_2.0' ? 'font-semibold' : ''}`}>{ABL[r.configuration] ?? r.configuration}</span>
                  <div className="h-[22px] bg-well"><div className="h-[22px]" style={{ width: `${r.jains_fairness_mean * 100}%`, background: r.configuration === 'Full_PAPS_2.0' ? '#0F766E' : '#5E646B' }} /></div>
                  <span className="mono text-[13px] text-right">{Number(r.jains_fairness_mean).toFixed(4)}</span>
                </div>
              ))}
            </div>
            <p className="text-[15px] leading-relaxed text-ink2 mt-4">The unmet-need term does the fairness work. Removing the starvation boost moves mean Jain from {full.jains_fairness_mean} to {noBeta.jains_fairness_mean}, i.e. no measurable effect in these runs. Dropping travel friction raises fairness but ignores shelf life.</p>
            <div className="cap">Mean Jain over seeds. Source: results/paps2_validation/paps2_ablation_results.csv</div>
          </div>
        </div>
      </section>
    </>
  );
}
