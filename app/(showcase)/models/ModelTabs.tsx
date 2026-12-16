'use client';
import { useState } from 'react';
import { MODELS } from '@/lib/data';

type Bar = { name: string; v: number; best?: boolean; baseline?: boolean };
const pretty = (m: string) => m.replace(/_/g, ' ').replace('Seasonal Naive Baseline', 'Seasonal naive').replace('XGBoost', 'XGBoost');

function build() {
  const per: Bar[] = MODELS.perishability.map((r) => ({ name: pretty(r.model), v: r.mae_hours })).sort((a, b) => a.v - b.v);
  const dem: Bar[] = MODELS.demand.map((r) => ({ name: pretty(r.model), v: r.r2, baseline: r.model.startsWith('Seasonal') })).sort((a, b) => b.v - a.v);
  const sur: Bar[] = MODELS.surplus.filter((r) => r.scenario === 'Operational_With_Ordered' || r.scenario === 'Operational').map((r) => ({ name: pretty(r.model), v: r.r2 })).sort((a, b) => b.v - a.v);
  const cl: Bar[] = MODELS.clustering.map((r) => ({ name: `Cluster ${r.spatial_cluster} · ${r.top_network}`, v: r.total_centers })).sort((a, b) => b.v - a.v);
  const ver = (sub: string) => MODELS.verification.filter((r) => String(r.scenario).includes(sub))[0];
  const bakeryLoco = ver('Bakery');
  const best = <T extends Bar>(xs: T[]) => xs.map((x, i) => ({ ...x, best: i === 0 && !x.baseline }));
  const surBest = MODELS.verification.find((r) => String(r.scenario).startsWith('Operational'));
  const nCentres = MODELS.clustering.reduce((a, r) => a + r.total_centers, 0);
  const perRow = MODELS.perishability.find((r) => r.model === 'Random_Forest')!;
  const demRow = MODELS.demand.find((r) => r.model === 'Random_Forest')!;
  const naive = MODELS.demand.find((r) => r.model.startsWith('Seasonal'))!;
  return [
    { label: 'Shelf life', dot: '#0F766E', task: 'REGRESSION · remaining_shelf_life_hours', title: 'How many hours is this food still safe?',
      head: `${perRow.mae_hours} h`, headLabel: `mean absolute error, about ${Math.round(perRow.mae_hours * 60)} minutes`,
      body: `Trained on ${perRow.train_obs + perRow.test_obs} simulated readings of Arrhenius decay with ±1.5 °C sensor noise. The model never sees the starting shelf life, so it infers it from category, storage and temperature.`,
      noteHead: 'Limitation.', note: `Leave the bakery category out and mean error jumps to ${bakeryLoco.reproduced_mae} h (R² ${bakeryLoco.reproduced_r2}). The model needs the category label, and the data is synthetic.`, warn: true,
      data: `Synthetic Arrhenius kinetics, ${perRow.train_obs + perRow.test_obs} rows`, split: `${perRow.train_obs} train · ${perRow.test_obs} test`, code: 'src/models/perishability',
      chartTitle: 'Mean absolute error', axis: 'hours · lower is better', rows: best(per), cap: 'Shelf-life error on the held-out set. Source: final_perishability_metrics.csv', digits: 3 },
    { label: 'Demand', dot: '#0F766E', task: 'REGRESSION · next-day sales', title: 'How much food will be needed tomorrow?',
      head: demRow.r2.toFixed(3), headLabel: 'R² on a time-ordered holdout',
      body: 'A rolling one-day-ahead forecast from sales lags and calendar features. Retail pastry demand stands in for NGO demand, since open NGO intake data does not exist at this resolution.',
      noteHead: 'Why it counts.', note: `It beats a seasonal-naive baseline (same day last week, R² ${naive.r2}). A model that cannot beat that baseline is not worth shipping.`, warn: false,
      data: `Green-AI Hub bakery data, ${demRow.train_obs + demRow.test_obs} rows`, split: `${demRow.train_obs} train · ${demRow.test_obs} test (time-ordered)`, code: 'src/models/demand',
      chartTitle: 'R² on holdout', axis: 'higher is better · grey = naive baseline', rows: best(dem), cap: 'Demand forecast quality. Source: final_demand_metrics.csv', digits: 3 },
    { label: 'Surplus', dot: '#E8590C', task: 'REGRESSION · unsold units per day', title: 'How much will a donor have left over?',
      head: surBest ? Number(surBest.reproduced_r2).toFixed(3) : '—', headLabel: `R² · weak · WAPE ${surBest?.reproduced_wape_pct}%`,
      body: 'Predicting leftovers is much harder than predicting sales. Even with the morning order quantity as input, the best model explains under 10% of the variance. Without it, every model is worse than predicting the mean.',
      noteHead: 'How we use it.', note: 'Only as a rough prior. The pipeline and the live app use the quantity the donor declares when posting surplus.', warn: true,
      data: 'Green-AI Hub bakery data', split: `${surBest?.train_samples} train · ${surBest?.test_samples} test`, code: 'src/models/surplus',
      chartTitle: 'R² on holdout (operational setting)', axis: 'higher is better · line marks 0', rows: best(sur), cap: 'Surplus forecast quality. Source: final_surplus_metrics.csv', digits: 3 },
    { label: 'NGO clusters', dot: '#8A9096', task: 'UNSUPERVISED · spatial K-means', title: 'Which NGOs behave alike?',
      head: Number(MODELS.clustering[0].silhouette_score_metric).toFixed(2), headLabel: `silhouette score, K = ${MODELS.clustering.length}`,
      body: `K-means on ${nCentres.toLocaleString()} food-bank locations in a metric projection (EPSG:27700) finds ${MODELS.clustering.length} regional groups. Re-running with different seeds gives identical clusters (ARI ${MODELS.clustering[0].cluster_stability_ari}).`,
      noteHead: 'Limitation.', note: 'The open data is from the UK GiveFood network. It shapes NGO need profiles; it does not describe Chennai.', warn: true,
      data: `GiveFood network, ${nCentres.toLocaleString()} centres with coordinates`, split: 'Unsupervised, all rows', code: 'src/data/ngo_and_shelflife_analysis.py',
      chartTitle: 'Centres per cluster', axis: `count of ${nCentres.toLocaleString()}`, rows: best(cl), cap: 'Cluster sizes. Source: final_ngo_clustering_metrics.csv', digits: 0 },
  ];
}

export function ModelTabs() {
  const M = build();
  const [i, setI] = useState(0);
  const m = M[i];
  const vals = m.rows.map((r) => r.v);
  const min = Math.min(0, ...vals), max = Math.max(...vals) * 1.05;
  const pos = (v: number) => ((v - min) / (max - min)) * 100;
  return (
    <>
      <div role="tablist" aria-label="Model" className="seg mt-10">
        {M.map((x, k) => (
          <button key={x.label} role="tab" aria-selected={k === i} onClick={() => setI(k)} id={`tab-${k}`} aria-controls="model-panel">
            <span className="mono text-[12px] opacity-70">0{k + 1}</span>{x.label}
            <span className="w-2 h-2 rounded-full" style={{ background: x.dot }} />
          </button>
        ))}
      </div>
      <div id="model-panel" role="tabpanel" aria-labelledby={`tab-${i}`} className="grid lg:grid-cols-[1fr_1.25fr] gap-14 items-start mt-12">
        <div>
          <div className="kicker">{m.task}</div>
          <h2 className="mt-2 text-[30px] md:text-[34px] font-semibold tracking-tight leading-[1.1]">{m.title}</h2>
          <div className="flex items-baseline gap-3.5 mt-6 py-4 border-t border-ink border-b border-rule">
            <span className="mono text-[48px] md:text-[56px] font-medium tracking-tight">{m.head}</span>
            <span className="text-[15px] text-ink2">{m.headLabel}</span>
          </div>
          <p className="mt-5 text-base leading-relaxed text-ink2">{m.body}</p>
          <div className={`mt-5 px-4 py-4 text-sm leading-relaxed ${m.warn ? 'bg-urgentbg' : 'bg-safebg'}`}><b className="font-semibold">{m.noteHead}</b> {m.note}</div>
          <dl className="mono grid grid-cols-[100px_minmax(0,1fr)] gap-x-3 gap-y-2 mt-6 text-[13px] text-ink2">
            <dt className="text-faint">data</dt><dd className="m-0">{m.data}</dd>
            <dt className="text-faint">split</dt><dd className="m-0">{m.split}</dd>
            <dt className="text-faint">code</dt><dd className="m-0">{m.code}</dd>
          </dl>
        </div>
        <figure className="m-0 bg-white border border-rule p-6">
          <div className="flex justify-between items-baseline gap-3 flex-wrap"><span className="font-semibold">{m.chartTitle}</span><span className="cap">{m.axis}</span></div>
          <div className="grid grid-cols-[minmax(110px,180px)_minmax(0,1fr)_64px] gap-x-3.5 gap-y-3 items-center mt-5">
            {m.rows.map((r) => {
              const z = pos(0), p = pos(r.v);
              return (
                <div key={r.name} className="contents">
                  <span className={`text-sm ${r.best ? 'font-semibold' : ''}`}>{r.name}</span>
                  <div className="relative h-[22px] bg-well" role="img" aria-label={`${r.name}: ${r.v}`}>
                    <div className="absolute h-[22px]" style={{ left: `${Math.min(z, p)}%`, width: `${Math.abs(p - z)}%`, background: r.baseline ? '#B5BAC0' : r.best ? m.dot === '#8A9096' ? '#0F766E' : m.dot : '#5E646B' }} />
                    <div className="absolute -top-1 -bottom-1 w-px bg-ink" style={{ left: `${z}%` }} />
                  </div>
                  <span className={`mono text-[13px] text-right ${r.best ? 'font-semibold' : ''}`}>{m.digits ? r.v.toFixed(m.digits) : r.v}</span>
                </div>
              );
            })}
          </div>
          <figcaption className="cap mt-5">Fig. {4 + i} — {m.cap}</figcaption>
        </figure>
      </div>
    </>
  );
}
