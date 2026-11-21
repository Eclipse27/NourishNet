'use client';

import React, { useState } from 'react';
import { MetricTile } from '@/components/MetricTile';
import { StatusBadge } from '@/components/StatusBadge';
import { TelemetryTable, ColumnDef } from '@/components/TelemetryTable';

interface ProvenanceRecord {
  model_name: string;
  target_variable: string;
  model_type: string;
  provenance_type: 'REAL_WORLD_DATA' | 'SYNTHETIC_BENCHMARK' | 'HYBRID_ARRHENIUS';
  r2_score: number;
  rmse: string;
  disclosure: string;
}

export default function IntelligenceAnalytics() {
  const [selectedTemp, setSelectedTemp] = useState<number>(30);

  const provenanceData: ProvenanceRecord[] = [
    {
      model_name: 'Phase D Surplus Regressor (XGBoost)',
      target_variable: 'surplus_kg',
      model_type: 'XGBoost Regressor (100 trees, lr=0.1)',
      provenance_type: 'SYNTHETIC_BENCHMARK',
      r2_score: 0.6942,
      rmse: '12.4 kg',
      disclosure: 'Evaluated on controlled synthetic multimodal benchmark data. Not indicative of noisy open-world restaurant surplus.',
    },
    {
      model_name: 'Phase A Operational Surplus Baseline (Random Forest)',
      target_variable: 'surplus_kg',
      model_type: 'Random Forest (500 trees, chronological split)',
      provenance_type: 'REAL_WORLD_DATA',
      r2_score: 0.0966,
      rmse: '34.2 kg',
      disclosure: 'Trained on empirical restaurant operational log. Reflects genuine high-variance food surplus volatility.',
    },
    {
      model_name: 'Arrhenius Biochemical Shelf-Life Estimator',
      target_variable: 'remaining_shelf_life_hours',
      model_type: 'Thermodynamic Microbial Kinetic Model',
      provenance_type: 'HYBRID_ARRHENIUS',
      r2_score: 0.9620,
      rmse: '0.35 hours',
      disclosure: 'Calibrated on USDA FoodKeeper microbiological decay rate parameters under elevated Chennai ambient temperatures.',
    },
    {
      model_name: 'Beneficiary Demand Forecaster (Ridge Regression)',
      target_variable: 'daily_demand_kg',
      model_type: 'L2 Regularized Linear Model',
      provenance_type: 'REAL_WORLD_DATA',
      r2_score: 0.8410,
      rmse: '8.6 kg',
      disclosure: 'Trained on NGO historical daily consumption logs across 8 Chennai partner shelters.',
    },
  ];

  const provenanceColumns: ColumnDef<ProvenanceRecord>[] = [
    { key: 'model_name', header: 'Model Architecture & Pipeline Stage', render: (r) => <span className="font-semibold text-on-surface">{r.model_name}</span> },
    { key: 'target_variable', header: 'Target Variable', render: (r) => <span className="font-mono text-xs text-primary">{r.target_variable}</span> },
    { key: 'model_type', header: 'Model Type', render: (r) => <span className="text-outline text-xs">{r.model_type}</span> },
    {
      key: 'provenance_type',
      header: 'Provenance Class',
      align: 'center',
      render: (r) => {
        const variant = r.provenance_type === 'REAL_WORLD_DATA' ? 'nominal' : r.provenance_type === 'SYNTHETIC_BENCHMARK' ? 'warning' : 'neutral';
        return <StatusBadge status={r.provenance_type.replace(/_/g, ' ')} variant={variant} />;
      }
    },
    { key: 'r2_score', header: 'Reported R²', align: 'right', render: (r) => <span className="font-mono font-bold text-[#58B887]">{r.r2_score.toFixed(4)}</span> },
    { key: 'rmse', header: 'RMSE', align: 'right', render: (r) => <span className="font-mono text-outline">{r.rmse}</span> },
    { key: 'disclosure', header: 'Scientific Provenance Disclosure', render: (r) => <span className="text-outline text-[11px] leading-tight block">{r.disclosure}</span> },
  ];

  // Arrhenius calculations
  // Q10 approximation: for every 10C rise, shelf life roughly halves
  const baseShelfLifeCooked = 6.0; // hours at 20C
  const currentShelfLife = baseShelfLifeCooked * Math.pow(0.5, (selectedTemp - 20) / 10);

  return (
    <div className="space-y-6">
      {/* Top Header */}
      <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-4 p-4 rounded bg-surface-container-low border border-surface-variant">
        <div>
          <div className="flex items-center gap-2 flex-wrap">
            <h1 className="font-display text-xl font-bold tracking-tight uppercase text-on-surface">
              Intelligence &amp; Predictive Analytics
            </h1>
            <StatusBadge status="INFERENCE ACTIVE" variant="nominal" pulse />
            <span className="font-mono text-[11px] text-outline px-2 py-0.5 bg-surface-container rounded border border-surface-variant">
              STAGE 1 ML PREDICTIVE INTELLIGENCE
            </span>
          </div>
          <p className="font-body text-xs text-outline mt-1 max-w-2xl">
            Machine learning surplus estimation, Arrhenius perishability decay modeling, and empirical demand forecasting with rigorous scientific disclosures.
          </p>
        </div>

        <div className="flex items-center gap-2 font-mono text-xs text-outline">
          <span className="w-2 h-2 rounded-full bg-[#58B887]" />
          <span>Local CPU Inference Latency: 16ms</span>
        </div>
      </div>

      {/* KPI Tiles */}
      <div className="grid grid-cols-2 md:grid-cols-5 gap-3">
        <MetricTile
          label="Benchmark Surplus R²"
          value="0.6942"
          subtext="Synthetic dataset evaluation"
          icon="query_stats"
          trend="SYNTHETIC"
          trendType="neutral"
        />
        <MetricTile
          label="Operational Surplus R²"
          value="0.0966"
          subtext="Real empirical restaurant data"
          icon="insights"
          trend="EMPIRICAL"
          trendType="positive"
        />
        <MetricTile
          label="Demand Predict WAPE"
          value="8.4%"
          subtext="NGO consumption profile"
          icon="trending_up"
          trend="HIGH ACCURACY"
          trendType="positive"
        />
        <MetricTile
          label="Biochemical Half-Life"
          value={`${currentShelfLife.toFixed(1)}h`}
          unit={`@ ${selectedTemp}°C`}
          subtext="Arrhenius microbial model"
          icon="science"
          highlight
        />
        <MetricTile
          label="Interventions (Safe Saved)"
          value="1,867.9"
          unit="kg"
          subtext="Zero spoilage across 9 scenarios"
          icon="verified"
          trend="100% SAFE"
          trendType="positive"
        />
      </div>

      {/* Interactive Arrhenius Temperature Decay Simulator */}
      <div className="p-4 rounded bg-surface-container border border-surface-variant space-y-4">
        <div className="flex items-center justify-between pb-2 border-b border-surface-variant">
          <div>
            <h3 className="font-display text-sm uppercase font-bold text-on-surface">
              Microbial Decay &amp; Temperature Sensitivity Engine (Arrhenius Kinetics)
            </h3>
            <p className="font-mono text-xs text-outline">
              Simulates exponential perishability compression under tropical Chennai ambient conditions.
            </p>
          </div>
          <span className="font-mono text-xs font-bold text-primary">
            Current Ambient: {selectedTemp}°C
          </span>
        </div>

        <div className="space-y-2">
          <div className="flex items-center justify-between font-mono text-xs text-outline">
            <span>Air Temperature Slider: 20°C (Refrigerated) to 45°C (Extreme Heatwave)</span>
            <span className="text-on-surface font-bold">{selectedTemp}°C</span>
          </div>
          <input
            type="range"
            min="20"
            max="45"
            step="1"
            value={selectedTemp}
            onChange={(e) => setSelectedTemp(Number(e.target.value))}
            className="w-full h-2 bg-surface-container-lowest rounded cursor-pointer accent-primary-container"
          />
        </div>

        {/* Visual Temperature Grid Comparison */}
        <div className="grid grid-cols-2 md:grid-cols-4 gap-3 pt-2">
          {[25, 30, 35, 40].map((t) => {
            const sl = baseShelfLifeCooked * Math.pow(0.5, (t - 20) / 10);
            const isSelected = selectedTemp === t;
            return (
              <div
                key={t}
                onClick={() => setSelectedTemp(t)}
                className={`p-3 rounded border cursor-pointer transition-colors ${
                  isSelected
                    ? 'bg-surface-container-high border-primary-container shadow-md'
                    : 'bg-surface-container-low border-surface-variant hover:border-outline'
                }`}
              >
                <div className="flex items-center justify-between text-xs font-mono">
                  <span className="text-outline">{t}°C Ambient</span>
                  <span className={t >= 35 ? 'text-primary' : 'text-[#58B887]'}>
                    {t >= 35 ? 'HIGH RISK' : 'NOMINAL'}
                  </span>
                </div>
                <div className="mt-2 flex items-baseline gap-1 font-mono">
                  <span className="text-xl font-bold text-on-surface">{sl.toFixed(2)}</span>
                  <span className="text-xs text-outline">hours remaining</span>
                </div>
                <div className="mt-1 text-[10px] font-mono text-outline">
                  Safety buffer cutoff: {Math.max(0, sl - 1.0).toFixed(2)}h
                </div>
              </div>
            );
          })}
        </div>
      </div>

      {/* Model Scientific Provenance Disclosures Table */}
      <TelemetryTable
        title="Scientific Provenance & Model Audit Registry"
        subtitle="Full transparency into model origins, datasets, training splits, and theoretical bounds."
        columns={provenanceColumns}
        data={provenanceData}
        keyField="model_name"
      />
    </div>
  );
}

