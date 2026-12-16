import type { Metadata } from 'next';
import { PageHead, Sec } from '@/components/Fig';
import { PIPELINES, fmt, summaryFor } from '@/lib/data';

export const metadata: Metadata = { title: 'Paper & team' };
const REPO = 'https://github.com/Eclipse27/nourishnet';

export default function PaperPage() {
  const ours = summaryFor(PIPELINES[0]);
  const best = Math.max(...PIPELINES.slice(1).map((p) => summaryFor(p).plan_level_safe_delivered_kg));
  return (
    <>
      <PageHead sec="§ 09 Paper" title="NourishNet: An Intelligent, Perishability-Aware and Fairness-Driven Food Rescue and Redistribution System">
        <p className="mt-5 text-lg">Dr. P. Balaji Srikaanth · S Rajat Pandey · Achintya Dwivedi</p>
        <p className="text-ink2">BTech major project · SRM Institute of Science and Technology</p>
        <div className="flex flex-wrap gap-3 mt-7">
          <a className="btn btn-ink" href={`${REPO}/blob/main/paper/paper.md`}>Read the paper</a>
          <a className="btn btn-line" href={`${REPO}/blob/main/paper/paper.tex`}>LaTeX source</a>
          <a className="btn btn-line" href={REPO}>Source code</a>
        </div>
      </PageHead>
      <section className="max-w-page mx-auto px-4 md:px-10 py-14 grid lg:grid-cols-2 gap-14">
        <div>
          <div className="kicker">ABSTRACT (SUMMARY)</div>
          <p className="mt-3 text-[17px] leading-relaxed">
            Surplus cooked food spoils within hours, and the people who most need it are rarely nearest to it. NourishNet predicts remaining shelf life,
            splits each donation across NGOs with a fairness- and perishability-aware rule (PAPS 2.0), and routes vans so every stop is handed over with a
            60-minute margin (PA-VRP). Across nine scenarios on a 17-site Chennai corridor it delivers {fmt(ours.plan_level_safe_delivered_kg, 0)} kg safely with {fmt(ours.expired_delivered_kg, 0)} kg past margin,
            against {fmt(best, 0)} kg for the best baseline.
          </p>
          <Sec className="mt-10">§ 09.2 Team</Sec>
          <ul className="mt-3 border-t border-ink">
            {[['Dr. P. Balaji Srikaanth', 'Project guide'], ['S Rajat Pandey', 'Student author'], ['Achintya Dwivedi', 'Student author']].map(([n, r]) => (
              <li key={n} className="flex justify-between py-3 border-b border-rule"><span className="font-semibold">{n}</span><span className="text-ink2">{r}</span></li>
            ))}
          </ul>
        </div>
        <div>
          <Sec>§ 09.1 Reproduce every number</Sec>
          <pre className="mono mt-3 p-5 bg-ink text-[#E6E8EA] text-[13px] leading-[1.75] overflow-x-auto">{`# Python 3, CPU only
pip install -r requirements.txt
python scripts/run_paps2_validation_suite.py
python scripts/run_phase_c_experiments.py
python scripts/run_phase_d_experiments.py
python scripts/verify_audit_reproduces.py
pytest tests/

# web data (checks scenarios 1-9 reproduce)
python scripts/export_frontend_data.py --check

# full stack
docker compose up --build`}</pre>
          <p className="cap mt-3">Seed 42 throughout; no GPU, no paid APIs. Running the experiment scripts rewrites results/; the audited copies are in git.</p>
        </div>
      </section>
    </>
  );
}
