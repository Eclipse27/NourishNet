import type { Metadata } from 'next';
import { PageHead } from '@/components/Fig';
import { MODELS } from '@/lib/data';

export const metadata: Metadata = { title: 'Data' };
const TAG: Record<string, string> = { PUBLIC: 'tag-safe', CURATED: 'tag-base', SYNTHETIC: 'tag-urgent' };

export default function DataPage() {
  return (
    <>
      <PageHead sec="§ 07 Data" title="Five datasets. Four public, one we generated, and we say which.">
        <p className="mt-4 text-lg leading-relaxed text-ink2 max-w-[760px]">No real donation logs were available for Chennai. Where data had to be synthetic, it is generated from a stated physical model with a fixed seed.</p>
      </PageHead>
      <section className="max-w-page mx-auto px-4 md:px-10 py-14">
        <div className="overflow-x-auto">
          <table className="tbl min-w-[960px]">
            <thead><tr><th scope="col">Dataset</th><th scope="col" className="r">Rows × cols</th><th scope="col">Licence</th><th scope="col">Origin</th><th scope="col">Used for</th><th scope="col">What to keep in mind</th></tr></thead>
            <tbody>{MODELS.datasets.map((d) => (
              <tr key={d.name}><th scope="row" className="!font-semibold">{d.name}<div className="mono text-[11px] text-faint font-normal">{d.path}</div></th>
                <td className="mono r">{d.rows.toLocaleString()} × {d.cols}</td><td>{d.licence}</td>
                <td><span className={`tag ${TAG[d.origin]}`}>{d.origin}</span></td><td>{d.used_for}</td><td>{d.note}</td></tr>
            ))}</tbody>
          </table>
        </div>
        <p className="cap mt-3">Row and column counts are read from the processed files by scripts/export_frontend_data.py. Clustering uses the {MODELS.clustering.reduce((a, r) => a + r.total_centers, 0).toLocaleString()} food banks with usable coordinates.</p>
        <div className="grid md:grid-cols-3 mt-12 border-t border-ink">
          <div className="pt-5 md:pr-6"><div className="kicker">SPLITS</div><p className="mt-2 text-[15px] leading-relaxed">Time-ordered split for sales data, so no future leaks into training. Leave-one-category-out for shelf life.</p></div>
          <div className="pt-5 md:px-6 md:border-l border-rule"><div className="kicker">SEED</div><p className="mt-2 text-[15px] leading-relaxed">Every random step uses seed 42. Re-running the scripts gives the same CSVs (one exception, documented on Limitations).</p></div>
          <div className="pt-5 md:pl-6 md:border-l border-rule"><div className="kicker">AUDIT</div><p className="mt-2 text-[15px] leading-relaxed">Provenance, licences and row counts are logged in docs/dataset_audit.md and results/csv/artifact_manifest.csv.</p></div>
        </div>
      </section>
    </>
  );
}
