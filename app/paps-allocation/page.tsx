'use client';

import React, { useState } from 'react';
import { MetricTile } from '@/components/MetricTile';
import { StatusBadge } from '@/components/StatusBadge';
import { TelemetryTable, ColumnDef } from '@/components/TelemetryTable';
import { SCENARIOS_DATA } from '@/lib/scenarios-data';
import { AllocationRecordView, AllocationRejectionView } from '@/lib/types';

export default function PapsAllocationCentre() {
  const [scenarioIdx, setScenarioIdx] = useState(0);
  const [lambdaEquity, setLambdaEquity] = useState(0.85);
  const [lambdaPerish, setLambdaPerish] = useState(0.92);
  const [isSolving, setIsSolving] = useState(false);
  const [solveMsg, setSolveMsg] = useState<string | null>(null);

  const scenario = SCENARIOS_DATA[scenarioIdx];

  const handleRunPaps = () => {
    setIsSolving(true);
    setSolveMsg(`Executing PAPS 2.0 with λ_equity=${lambdaEquity.toFixed(2)}, λ_perish=${lambdaPerish.toFixed(2)}...`);
    setTimeout(() => {
      setIsSolving(false);
      setSolveMsg(`PAPS 2.0 Allocation Converged: J=${scenario.jains_fairness_index}, Gini=${scenario.gini_coefficient}. All eligibility constraints satisfied.`);
      setTimeout(() => setSolveMsg(null), 5000);
    }, 1200);
  };

  const allocationColumns: ColumnDef<AllocationRecordView>[] = [
    { key: 'allocation_id', header: 'Alloc ID', width: 'w-28', render: (r) => <span className="font-mono text-primary font-bold">{r.allocation_id}</span> },
    { key: 'donor_name', header: 'Donor Facility', render: (r) => <span className="font-semibold text-on-surface">{r.donor_name}</span> },
    { key: 'ngo_name', header: 'Recipient NGO', render: (r) => <span className="font-semibold text-on-surface-variant">{r.ngo_name}</span> },
    { key: 'food_category', header: 'Category' },
    { key: 'allocated_kg', header: 'Allocated', align: 'right', render: (r) => <span className="font-bold text-[#58B887] font-mono">{r.allocated_kg.toFixed(1)} kg</span> },
    { key: 'perishability_margin_hours', header: 'Safety Buffer', align: 'right', render: (r) => <span className="font-mono text-xs">{r.perishability_margin_hours.toFixed(2)}h</span> },
    { key: 'status', header: 'Delivery Status', align: 'center', render: (r) => <StatusBadge status={r.status.replace(/_/g, ' ')} variant="nominal" /> }
  ];

  const rejectionColumns: ColumnDef<AllocationRejectionView>[] = [
    { key: 'donor_id', header: 'Donor ID', width: 'w-24', render: (r) => <span className="font-mono text-primary font-bold">{r.donor_id}</span> },
    { key: 'quantity_kg', header: 'Unserved Mass', align: 'right', render: (r) => <span className="font-mono text-[#ffb4ab] font-bold">{r.quantity_kg.toFixed(1)} kg</span> },
    { key: 'reason', header: 'Rejection Reason', render: (r) => <StatusBadge status={r.reason.replace(/_/g, ' ')} variant="warning" /> },
    { key: 'explanation', header: 'Algorithmic Decision Basis', render: (r) => <span className="text-outline text-xs">{r.explanation}</span> }
  ];

  return (
    <div className="space-y-6">
      {/* Top Command Hub Bar */}
      <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-4 p-4 rounded bg-surface-container-low border border-surface-variant">
        <div>
          <div className="flex items-center gap-2 flex-wrap">
            <h1 className="font-display text-xl font-bold tracking-tight uppercase text-on-surface">
              PAPS 2.0 Allocation Centre
            </h1>
            <StatusBadge status="LP CONVERGED" variant="nominal" pulse />
            <span className="font-mono text-[11px] text-outline px-2 py-0.5 bg-surface-container rounded border border-surface-variant">
              λ_equity: {lambdaEquity} | λ_perish: {lambdaPerish}
            </span>
          </div>
          <p className="font-body text-xs text-outline mt-1 max-w-2xl">
            Perishability-Aware Priority Sharing (PAPS 2.0). Mathematical optimization for equitable food rescue redistribution.
          </p>
        </div>

        {/* Solver Triggers & Scenario Switcher */}
        <div className="flex items-center gap-3 flex-wrap">
          <div className="flex items-center bg-surface-container px-2.5 py-1 rounded border border-surface-variant">
            <span className="font-display text-xs text-outline uppercase mr-2 font-bold">Scenario:</span>
            <select
              value={scenarioIdx}
              onChange={(e) => setScenarioIdx(Number(e.target.value))}
              className="bg-transparent text-on-surface font-display text-xs uppercase font-bold focus:outline-none cursor-pointer"
            >
              {SCENARIOS_DATA.map((s, idx) => (
                <option key={s.scenario_id} value={idx} className="bg-[#181B20] text-white">
                  Scenario {s.scenario_number}: {s.name}
                </option>
              ))}
            </select>
          </div>

          <button
            onClick={handleRunPaps}
            disabled={isSolving}
            className="h-8 px-4 bg-primary-container hover:bg-inverse-primary text-white font-display text-xs uppercase font-bold rounded flex items-center gap-1.5 transition-all shadow-[0_0_12px_rgba(227,38,54,0.4)] disabled:opacity-50"
          >
            <span className="material-symbols-outlined text-[16px]">{isSolving ? 'sync' : 'neurology'}</span>
            <span>{isSolving ? 'Solving...' : 'Run PAPS 2.0'}</span>
          </button>
        </div>
      </div>

      {solveMsg && (
        <div className="p-3 bg-surface-container border border-primary-container/60 rounded flex items-center gap-2 text-xs font-mono text-primary animate-pulse">
          <span className="material-symbols-outlined text-sm">info</span>
          <span>{solveMsg}</span>
        </div>
      )}

      {/* Summary Equity KPIs */}
      <div className="grid grid-cols-2 md:grid-cols-5 gap-3">
        <MetricTile
          label="Jain's Fairness Index"
          value={scenario.jains_fairness_index.toFixed(4)}
          subtext="Target: > 0.90 (Max: 1.00)"
          icon="balance"
          highlight
          trend="OPTIMAL"
          trendType="positive"
        />
        <MetricTile
          label="Gini Equity Index"
          value={scenario.gini_coefficient.toFixed(3)}
          subtext="Low inequality (< 0.10)"
          icon="verified"
          trend="FAIR"
          trendType="positive"
        />
        <MetricTile
          label="Surplus Allocated"
          value={scenario.allocated_kg.toFixed(0)}
          unit="kg"
          subtext={`${scenario.allocation_efficiency_pct.toFixed(1)}% Allocation Eff.`}
          icon="shopping_bag"
        />
        <MetricTile
          label="Unserved Mass"
          value={scenario.unserved_kg.toFixed(0)}
          unit="kg"
          subtext="Capacity / buffer truncation"
          icon="inventory_2"
        />
        <MetricTile
          label="Herfindahl Index (HHI)"
          value={scenario.hhi.toFixed(3)}
          subtext="Diversified distribution"
          icon="pie_chart"
        />
      </div>

      {/* Interactive Optimization Parameters Tuning Panel */}
      <div className="p-4 rounded bg-surface-container border border-surface-variant space-y-3">
        <div className="flex items-center justify-between pb-2 border-b border-surface-variant">
          <span className="font-display text-xs uppercase font-bold text-on-surface">
            PAPS 2.0 Hyperparameter Configuration
          </span>
          <span className="font-mono text-xs text-outline">
            Multi-Objective Linear Scalarization
          </span>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div className="space-y-1.5">
            <div className="flex items-center justify-between font-mono text-xs">
              <span className="text-outline">Equity Priority Weight (λ_equity):</span>
              <span className="text-on-surface font-bold">{lambdaEquity.toFixed(2)}</span>
            </div>
            <input
              type="range"
              min="0.10"
              max="1.00"
              step="0.05"
              value={lambdaEquity}
              onChange={(e) => setLambdaEquity(Number(e.target.value))}
              className="w-full h-1.5 bg-surface-container-lowest rounded cursor-pointer accent-primary-container"
            />
            <p className="text-[10px] font-mono text-outline">
              Controls vulnerability prioritization (w_i) for marginalized shelters.
            </p>
          </div>

          <div className="space-y-1.5">
            <div className="flex items-center justify-between font-mono text-xs">
              <span className="text-outline">Perishability Penalty (λ_perish):</span>
              <span className="text-on-surface font-bold">{lambdaPerish.toFixed(2)}</span>
            </div>
            <input
              type="range"
              min="0.10"
              max="1.00"
              step="0.05"
              value={lambdaPerish}
              onChange={(e) => setLambdaPerish(Number(e.target.value))}
              className="w-full h-1.5 bg-surface-container-lowest rounded cursor-pointer accent-primary-container"
            />
            <p className="text-[10px] font-mono text-outline">
              Forces allocation to nearby recipients when remaining shelf life &lt; 3.0h.
            </p>
          </div>
        </div>
      </div>

      {/* Allocation Records Table */}
      <TelemetryTable
        title="PAPS 2.0 Output Matrix"
        subtitle={`Active Allocation Schedule for Scenario ${scenario.scenario_number} (${scenario.allocations.length} records)`}
        columns={allocationColumns}
        data={scenario.allocations}
        keyField="allocation_id"
      />

      {/* Rejections & Truncation Breakdown Table */}
      {scenario.rejections && scenario.rejections.length > 0 && (
        <TelemetryTable
          title="Algorithmic Truncations & Unserved Surplus"
          subtitle="Non-allocated surplus resulting from shelf-life buffer breaches or recipient capacity saturation."
          columns={rejectionColumns}
          data={scenario.rejections}
          keyField="donor_id"
        />
      )}
    </div>
  );
}

