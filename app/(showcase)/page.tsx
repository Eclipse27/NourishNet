import Link from 'next/link';
import { Fig, Sec } from '@/components/Fig';
import { ShipmentClock } from '@/components/ShipmentClock';
import { PIPELINES, PIPELINE_LABEL, fmt, fmtJ, summaryFor, totalSupply } from '@/lib/data';
import { RECORDED } from '@/lib/recorded';

export default function Home() {
  const s1 = RECORDED.S1;
  const example = s1.shipments.find((s) => s.code === 'S021') ?? s1.shipments.find((s) => s.status === 'SAFE')!;
  const lot = s1.lots.find((l) => l.donor_id === example.donor_id);
  const ours = summaryFor(PIPELINES[0]);
  const prop = summaryFor(PIPELINES[3]);
  const bars = PIPELINES.map((p) => ({ p, v: summaryFor(p).plan_level_safe_delivered_kg as number }));
  const supply = totalSupply();
  const baselinesExpired = PIPELINES.slice(1).map((p) => fmt(summaryFor(p).expired_delivered_kg, 0)).join(', ');
  return (
    <>
      <section className="gridbg border-b border-rule">
        <div className="max-w-page mx-auto px-4 md:px-10 pt-16 md:pt-[88px] pb-20 grid lg:grid-cols-2 gap-16 items-center">
          <div>
            <div className="kicker text-[13px]">BTech CSE major project · SRM IST · 2026</div>
            <h1 className="mt-4 text-[44px] md:text-[68px] leading-[1.02] font-semibold tracking-[-0.035em]">Rescuing food before the clock runs out.</h1>
            <p className="mt-6 text-[19px] leading-[1.55] text-ink2 max-w-[540px]">
              NourishNet predicts how long donated food stays safe, shares it fairly between NGOs, and routes vans so every drop lands with at least an hour to spare.
            </p>
            <div className="flex flex-wrap gap-3 mt-8">
              <Link href="/signin" className="btn btn-safe" style={{ minHeight: 44 }}>Open the app</Link>
              <Link href="/signup" className="btn btn-line" style={{ minHeight: 44 }}>Join as a kitchen or NGO</Link>
              <Link href="/paper" className="btn btn-line" style={{ minHeight: 44 }}>Read the IEEE paper</Link>
            </div>
          </div>
          <Fig n={1} caption={<>One real shipment from recorded run S1 ({example.donor_label} → {example.ngo_label}). The router only accepts a stop if arrival + 15 min service + 60 min buffer ≤ predicted shelf life. Times are minutes from dispatch.</>}
            source="lib/generated/recorded_runs.json (S1)">
            <ShipmentClock s={example} lot={lot} />
          </Fig>
        </div>
      </section>

      <section className="max-w-page mx-auto px-4 md:px-10 py-20">
        <Sec>§ Results at a glance</Sec>
        <div className="grid lg:grid-cols-[1.4fr_1fr] gap-16 mt-3.5 items-start">
          <div>
            <h2 className="m-0 text-[30px] md:text-[36px] font-semibold tracking-[-0.025em] leading-[1.12]">Same allocation budget. Very different amounts arrive safely.</h2>
            <Fig n={2} className="mt-8" caption={`Kilograms delivered by plans whose every stop clears the 60-min margin, summed over the 9 Phase D scenarios (${fmt(supply, 0)} kg supply).`}
              source="results/phase_d/csv/phase_d_summary_metrics.csv">
              <div className="grid grid-cols-[minmax(120px,200px)_minmax(0,1fr)_80px] gap-x-4 gap-y-3.5 items-center text-[15px]">
                {bars.map(({ p, v }, k) => (
                  <div key={p} className="contents">
                    <span className={k === 0 ? 'font-semibold' : ''}>{PIPELINE_LABEL[p]}</span>
                    <div className="h-[26px] bg-well"><div className="h-[26px]" style={{ width: `${Math.max(0.4, (v / bars[0].v) * 79.8)}%`, background: k === 0 ? '#0F766E' : '#8A9096' }} /></div>
                    <span className={`mono text-right ${k === 0 ? 'font-medium' : ''}`}>{fmt(v)}</span>
                  </div>
                ))}
              </div>
            </Fig>
          </div>
          <div className="flex flex-col border-t border-ink">
            <div className="py-5 border-b border-rule"><div className="mono text-[40px] font-medium tracking-tight">{fmt(ours.expired_delivered_kg, 0)} kg</div>
              <div className="text-[15px] text-ink2 mt-1">delivered past its safety margin by the proposed pipeline. Baselines: {baselinesExpired} kg too late.</div></div>
            <div className="py-5 border-b border-rule"><div className="mono text-[40px] font-medium tracking-tight">{fmtJ(ours.jains_fairness_index)}</div>
              <div className="text-[15px] text-ink2 mt-1">mean Jain fairness index across NGOs. Proportional sharing scores {Number(prop.jains_fairness_index).toFixed(3)}, but none of its route plans pass the safety check.</div></div>
            <div className="py-5 border-b border-rule"><div className="mono text-[40px] font-medium tracking-tight">{fmt(ours.unserved_allocated_kg)} kg</div>
              <div className="text-[15px] text-ink2 mt-1">allocated but held back on purpose, rather than delivered unsafe. We report it, not hide it.</div></div>
            <div className="cap mt-3">Source: phase_d_summary_metrics.csv</div>
          </div>
        </div>
      </section>

      <section className="bg-ink text-paper">
        <div className="max-w-page mx-auto px-4 md:px-10 py-20">
          <div className="mono text-[13px] text-[#F59E6B]">§ How it works</div>
          <h2 className="mt-3.5 mb-10 text-[30px] md:text-[36px] font-semibold tracking-[-0.025em] max-w-[760px] leading-[1.12]">Four stages, each with its own model, baseline and check.</h2>
          <div className="grid sm:grid-cols-2 lg:grid-cols-4 border border-[#3A4048]">
            {[
              ['/models', '01 · Predict', 'Surplus, demand and shelf life', 'Random forest on bakery data and Arrhenius decay kinetics.', 'src/models'],
              ['/allocation', '02 · Allocate', 'PAPS 2.0 fair sharing', 'Weighs priority, unmet need, starvation and travel against shelf life.', 'src/allocation'],
              ['/routing', '03 · Route', 'PA-VRP insertion', 'Urgency-ordered pickups and drops on a real 17-site OSRM road network.', 'src/routing'],
              ['/system', '04 · Verify', 'Invariant checks', 'Mass conservation, safety margin and shift limit, checked on every run.', 'src/pipeline'],
            ].map(([href, n, t, d, code]) => (
              <Link key={href} href={href} className="p-6 border-b lg:border-b-0 lg:border-r border-[#3A4048] last:border-r-0 no-underline flex flex-col gap-3 min-h-[220px] hover:bg-[#1C2026]">
                <span className="mono text-[13px] text-[#9AA1A8]">{n}</span>
                <span className="text-[22px] font-semibold">{t}</span>
                <span className="text-sm leading-relaxed text-[#C9CDD1]">{d}</span>
                <span className="mono mt-auto text-[12px] text-[#F59E6B]">{code} →</span>
              </Link>
            ))}
          </div>
        </div>
      </section>
    </>
  );
}
