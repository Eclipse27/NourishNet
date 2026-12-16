import type { Metadata } from 'next';
import { Fig, PageHead, Sec } from '@/components/Fig';
import SiteMap from '@/components/SiteMap';
import { PHASE_C, SITES } from '@/lib/data';
import { RoutingCompare } from './RoutingCompare';

export const metadata: Metadata = { title: 'Routing' };

export default function RoutingPage() {
  const rows = PHASE_C.scenario_comparison;
  const ids = Array.from(new Set(rows.map((r) => r.scenario_id)));
  const by = (alg: string) => rows.filter((r) => String(r.algorithm).includes(alg));
  const violScen = (alg: string) => by(alg).filter((r) => r.perishability_violations > 0).length;
  const s1 = (alg: string) => by(alg).find((r) => r.scenario_id === ids[0])!;
  const overhead = (s1('PA-VRP').total_distance_km / s1('Nearest').total_distance_km - 1) * 100;
  const incomplete = by('PA-VRP').filter((r) => r.completion_rate_pct < 100);
  return (
    <>
      <PageHead sec="§ 05 Routing · PA-VRP" title="The shortest route is not the safe route.">
        <p className="mt-4 text-lg leading-relaxed text-ink2 max-w-[760px]">Classic routing minimises kilometres. Ours inserts each stop only where the food still arrives with an hour to spare, and visits the most urgent food first.</p>
        <div className="grid md:grid-cols-2 gap-0 mt-8 border border-ink bg-white">
          <div className="p-6 md:border-r border-rule"><div className="eq text-[26px]">a<sub>k</sub> + s<sub>k</sub> + 60 ≤ RSL<sub>k</sub></div><p className="mt-3 text-[15px] leading-relaxed text-ink2">Arrival plus 15-min service plus a 60-minute buffer must stay under the remaining shelf life of every item on board. A position that breaks this for any item is rejected, even if it is on the way.</p></div>
          <div className="p-6"><div className="eq text-[26px]">u<sub>k</sub> = (1 / RSL<sub>k</sub>) · (1 + d<sub>k</sub> / 25)</div><p className="mt-3 text-[15px] leading-relaxed text-ink2">Urgency index: food with fewer hours left, and farther to travel, is inserted first (RSL floored at 0.5 h, d = road km donor→NGO).</p></div>
        </div>
        <div className="cap mt-3">Eq. 2, 3 — src/routing/perishability.py, src/routing/engine.py (calculate_urgency_index). Shift limit 480 min: checked after routing by default; optional enforcement during insertion.</div>
      </PageHead>
      <section className="max-w-page mx-auto px-4 md:px-10 py-14">
        <Fig n={8} caption="17 sites on the GST Road corridor. Squares: depot (black) and donors; circles: NGOs. Generic labels; locations from the site table. Map © OpenStreetMap contributors."
          source="data/processed/chennai_rescue_nodes_clean.csv">
          <SiteMap sites={SITES} height={480} />
        </Fig>
      </section>
      <section className="border-t border-rule bg-white">
        <div className="max-w-page mx-auto px-4 md:px-10 py-14">
          <Sec>§ 05.1 Three routers, {ids.length} scenarios</Sec>
          <RoutingCompare />
          <div className="grid md:grid-cols-3 mt-8 border-t border-ink">
            <div className="py-5 md:pr-6 md:border-r border-rule"><div className="mono text-[34px] font-medium">{violScen('PA-VRP')} of {ids.length}</div><div className="text-[15px] text-ink2">scenarios where PA-VRP planned a stop that breaks the shelf-life margin. Nearest neighbour breaks it in {violScen('Nearest')}, Clarke–Wright in {violScen('Clarke')}.</div></div>
            <div className="py-5 md:px-6 md:border-r border-rule"><div className="mono text-[34px] font-medium">+{overhead.toFixed(0)}%</div><div className="text-[15px] text-ink2">more distance than nearest neighbour in scenario 1. Safety is paid for in kilometres.</div></div>
            <div className="py-5 md:pl-6"><div className="mono text-[34px] font-medium">{incomplete.map((r) => `${Number(r.completion_rate_pct).toFixed(0)}%`).join(' / ') || '100%'}</div><div className="text-[15px] text-ink2">PA-VRP completion where it fell short ({incomplete.map((r) => r.scenario_id.replace('SCENARIO_0', 'S')).join(', ')}). When food cannot arrive safely, it is left unserved rather than delivered late.</div></div>
          </div>
          <div className="cap mt-3">Source: results/phase_c/csv/phase_c_scenario_comparison.csv</div>
        </div>
      </section>
    </>
  );
}
