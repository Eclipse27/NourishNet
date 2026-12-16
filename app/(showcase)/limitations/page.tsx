import type { Metadata } from 'next';
import { PageHead } from '@/components/Fig';
import { MODELS, PAPS, PIPELINES, SCENARIO_IDS, V2, fmt, summaryFor } from '@/lib/data';

export const metadata: Metadata = { title: 'Limitations' };

export default function LimitsPage() {
  const loco = MODELS.verification.find((r) => String(r.scenario).includes('Bakery'))!;
  const inDist = MODELS.verification.find((r) => String(r.scenario).startsWith('Primary'))!;
  const sur = MODELS.verification.find((r) => String(r.scenario).startsWith('Operational'))!;
  const full = PAPS.ablation.find((r) => r.configuration === 'Full_PAPS_2.0')!;
  const noB = PAPS.ablation.find((r) => r.configuration === 'No_Anti_Starvation_Boost')!;
  const ar = V2.allocator_router_summary;
  const fcfsPa = ar?.find((r) => r.allocator === 'FCFS');
  const papsPa = ar?.find((r) => r.allocator === 'PAPS 2.0');
  const L: [string, string, string, string][] = [
    ['No field trial', `All results come from ${SCENARIO_IDS.length} designed scenarios on 17 sites. No food was moved.`, 'open', 'A pilot with one campus kitchen and two NGOs, logging real hand-off times.'],
    ['Shelf-life model is trained on its own formula', `R² ${inDist.reproduced_r2} on synthetic Arrhenius data. Held-out bakery items: MAE ${loco.reproduced_mae} h, R² ${loco.reproduced_r2}.`, 'open', 'Sensory or microbial shelf-life measurements for the most donated dishes.'],
    ['Surplus forecasting is weak', `Best R² ${sur.reproduced_r2}, WAPE ${sur.reproduced_wape_pct}%. The pipeline and app use declared quantities, not forecasts.`, 'open', 'Donor-side logging of daily leftovers; treat forecasts as a planning hint only.'],
    ['Safety mostly comes from the router', fcfsPa && papsPa ? `FCFS + PA-VRP delivers ${fmt(fcfsPa.shipment_safe_delivered_kg)} safe kg vs ${fmt(papsPa.shipment_safe_delivered_kg)} for PAPS + PA-VRP, both with zero past margin (results/v2/allocator_router). PAPS adds fairness, not safety.` : 'Allocator × router matrix not yet generated.', 'open', 'Report the allocator and router as separate contributions.'],
    ['Starvation boost has no measured effect', `Removing β changes mean Jain from ${full.jains_fairness_mean} to ${noB.jains_fairness_mean}. The unmet-need term already prevents starvation.`, 'open', 'Test longer horizons, or drop the term.'],
    ['Web app and live operations', 'The app now calls the Python pipeline through the FastAPI service and records QR hand-offs in a hash-chained custody log. Recorded runs remain as a clearly labelled fallback. Vehicle telemetry and GPS are not connected; times on routes are planned, not measured.', 'partly addressed', 'Driver GPS pings and actual arrival times fed back into the custody log.'],
    ['Shift limit checked after routing', 'In the audited runs the 480-minute shift is verified once routes exist. A new opt-in flag enforces it during insertion (off by default so audited numbers are unchanged); the live dispatch screen turns it on.', 'partly addressed', 'Re-run the full study with the flag on and report the difference (results/v2/shift_enforced).'],
    ['min_drop_size_kg was not applied', 'The allocation engine defined a 5 kg minimum drop but never used it (S1 has a 2.87 kg drop). It is now an opt-in flag; defaults keep audited behaviour.', 'partly addressed', 'Decide on a policy with partner NGOs; see results/v2/min_drop for the effect.'],
    ['Proportional baseline is not bit-for-bit reproducible', `Re-running scripts/final_numerical_consistency_audit.py changes some Baseline 3 (Prop + NN) rows; the proposed pipeline reproduces exactly (${fmt(summaryFor(PIPELINES[0]).shipment_safe_delivered_kg)} kg).`, 'open', 'Fix iteration order in the baseline and regenerate its rows into results/v2.'],
  ];
  return (
    <>
      <PageHead sec="§ 08 Limitations" title="What this project does not show.">
        <p className="mt-4 text-lg leading-relaxed text-ink2 max-w-[760px]">A simulation study on one corridor. These are the places a reviewer should push, listed before they have to ask.</p>
      </PageHead>
      <section className="max-w-page mx-auto px-4 md:px-10 py-14">
        <ol className="border-t border-ink">
          {L.map(([t, d, st, next], k) => (
            <li key={t} className="grid md:grid-cols-[64px_minmax(0,1.3fr)_minmax(0,1fr)] gap-4 py-6 border-b border-rule">
              <span className="mono text-urgenttext text-[15px]">L{k + 1}</span>
              <div><div className="font-semibold text-lg flex flex-wrap items-center gap-3">{t}<span className={`tag ${st === 'open' ? 'tag-urgent' : 'tag-safe'}`}>{st.toUpperCase()}</span></div><p className="mt-2 text-[15px] leading-relaxed text-ink2">{d}</p></div>
              <div><div className="kicker">NEXT</div><p className="mt-1 text-[15px] leading-relaxed">{next}</p></div>
            </li>
          ))}
        </ol>
      </section>
    </>
  );
}
