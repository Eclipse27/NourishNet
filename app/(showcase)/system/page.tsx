import type { Metadata } from 'next';
import { Fig, PageHead, Sec } from '@/components/Fig';
import { PIPELINES, reconciledFor } from '@/lib/data';
import { StageExplorer } from './StageExplorer';

export const metadata: Metadata = { title: 'System' };

export default function SystemPage() {
  const ours = reconciledFor(PIPELINES[0]);
  return (
    <>
      <PageHead sec="§ 02 System architecture" title="Four stages pass typed records to each other. Click one.">
        <Fig caption="Pipeline stages and their data contracts (src/pipeline/contracts.py, orchestrator.py)." n={3}>
          <StageExplorer />
        </Fig>
      </PageHead>
      <section className="max-w-page mx-auto px-4 md:px-10 py-16">
        <Sec>§ 02.1 Checks run on every plan</Sec>
        <div className="grid md:grid-cols-3 mt-4 border-t border-ink">
          <div className="py-6 md:pr-6 md:border-r border-rule"><div className="font-semibold">Mass conservation</div><div className="eq text-[22px] my-3.5">Σ allocated + Σ unallocated = Σ supply</div><div className="text-sm leading-relaxed text-ink2">No kilogram is created or lost between allocation and routing (0.05 kg tolerance).</div></div>
          <div className="py-6 md:px-6 md:border-r border-rule"><div className="font-semibold">Safety margin</div><div className="eq text-[22px] my-3.5">a<sub>k</sub> + s<sub>k</sub> + 60 ≤ RSL<sub>k</sub></div><div className="text-sm leading-relaxed text-ink2">Every drop is handed over an hour before predicted spoilage. Enforced inside the router.</div></div>
          <div className="py-6 md:pl-6"><div className="font-semibold">Driver shift</div><div className="eq text-[22px] my-3.5">T<sub>route</sub> ≤ 480 min</div><div className="text-sm leading-relaxed text-ink2">Checked after routing in the audited runs (optionally during insertion, new flag). Longest audited tour: {ours.max_vehicle_tour_hours} h.</div></div>
        </div>
      </section>
      <section className="border-t border-rule bg-white">
        <div className="max-w-page mx-auto px-4 md:px-10 py-16 grid md:grid-cols-2 gap-14">
          <div>
            <Sec>§ 02.2 Stack</Sec>
            <dl className="mt-4 grid grid-cols-[130px_minmax(0,1fr)] text-[15px] border-t border-ink">
              {[
                ['Models', 'Python 3, scikit-learn, pandas, CPU only'],
                ['Optimisation', 'PAPS 2.0 and PA-VRP in pure Python, networkx'],
                ['Road network', 'OSRM distance and time matrices, 17 sites'],
                ['API', 'FastAPI, SQLAlchemy, Alembic, PostgreSQL (SQLite for dev), JWT roles'],
                ['Web', 'Next.js 14, TypeScript, Tailwind, Leaflet + OpenStreetMap'],
                ['Tests', 'pytest (research + API), Playwright end-to-end, GitHub Actions'],
                ['Budget', '₹0 · open data, open source, laptop hardware'],
              ].map(([k, v]) => (
                <div key={k} className="contents"><dt className="py-3 border-b border-rule font-semibold">{k}</dt><dd className="m-0 py-3 border-b border-rule">{v}</dd></div>
              ))}
            </dl>
          </div>
          <div>
            <Sec>§ 02.3 Repository</Sec>
            <pre className="mono mt-4 p-5 bg-ink text-[#E6E8EA] text-[13px] leading-[1.75] overflow-x-auto">{`src/
  models/        # surplus, demand, shelf life
  allocation/    # PAPS 2.0 engine + baselines
  routing/       # PA-VRP, NN, Clarke–Wright
  pipeline/      # orchestrator, contracts
api/             # FastAPI service, DB, auth
app/  components/  lib/   # Next.js web app
data/            # raw → processed
results/         # audited CSVs, phases A–D
results/v2/      # new experiments (this branch)
scripts/         # run_* to reproduce each phase
tests/           # pytest; e2e/ Playwright`}</pre>
          </div>
        </div>
      </section>
    </>
  );
}
