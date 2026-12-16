import type { Metadata } from 'next';
import { PageHead, Sec } from '@/components/Fig';
import { MODELS } from '@/lib/data';
import { ModelTabs } from './ModelTabs';

export const metadata: Metadata = { title: 'Models' };

export default function ModelsPage() {
  return (
    <>
      <PageHead sec="§ 03 Prediction models" title="Four models. Two work well, one is weak, and we say which.">
        <ModelTabs />
      </PageHead>
      <section className="bg-white">
        <div className="max-w-page mx-auto px-4 md:px-10 py-14">
          <Sec>§ 03.1 Verification matrix, as recorded</Sec>
          <div className="overflow-x-auto mt-4">
            <table className="tbl min-w-[900px]">
              <thead><tr><th scope="col">Subsystem</th><th scope="col">Setting</th><th scope="col">Algorithm</th><th scope="col" className="r">MAE</th><th scope="col" className="r">R²</th><th scope="col" className="r">WAPE %</th><th scope="col">Verdict</th></tr></thead>
              <tbody>
                {MODELS.verification.map((r, k) => (
                  <tr key={k}>
                    <th scope="row">{r.subsystem}</th><td>{r.scenario}</td><td>{String(r.best_algorithm).replace(/_/g, ' ')}</td>
                    <td className="mono r">{r.reproduced_mae ?? '—'}</td><td className="mono r">{r.reproduced_r2 ?? '—'}</td><td className="mono r">{r.reproduced_wape_pct ?? '—'}</td>
                    <td className="text-[13px]">{r.verdict}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <div className="cap mt-3">Source: results/csv/final_ml_verification_matrix.csv · seed 42 · CPU only</div>
        </div>
      </section>
    </>
  );
}
