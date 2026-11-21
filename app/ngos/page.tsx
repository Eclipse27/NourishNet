'use client';

import React, { useState } from 'react';
import { MetricTile } from '@/components/MetricTile';
import { StatusBadge } from '@/components/StatusBadge';
import { TelemetryTable, ColumnDef } from '@/components/TelemetryTable';
import { CHENNAI_NODES } from '@/lib/chennai-data';
import { NGOItem } from '@/lib/types';

export default function NGODirectory() {
  const [selectedNGO, setSelectedNGO] = useState<NGOItem | null>(null);

  const ngos: NGOItem[] = Object.values(CHENNAI_NODES)
    .filter((n) => n.node_type === 'recipient')
    .map((n) => ({
      ngo_id: n.node_id,
      name: n.name,
      lat: n.lat,
      lon: n.lon,
      daily_demand_kg: Math.round(n.capacity_kg * 0.6),
      storage_capacity_kg: n.capacity_kg,
      current_inventory_kg: Math.round(n.capacity_kg * 0.25),
      vulnerability_weight: n.priority_weight,
      accepted_categories: ['Cooked Meals', 'Fresh Produce', 'Packaged Food', 'Bakery / Pastry'],
      accepted_dietary: ['Any', 'Vegetarian'],
      is_verified: true,
      is_active: true,
      zone: n.zone,
    }));

  const columns: ColumnDef<NGOItem>[] = [
    { key: 'ngo_id', header: 'Node Code', width: 'w-24', render: (r) => <span className="font-mono text-primary font-bold">{r.ngo_id}</span> },
    { key: 'name', header: 'Recipient Welfare Organization', render: (r) => <span className="font-semibold text-on-surface">{r.name}</span> },
    { key: 'zone', header: 'Chennai Zone', render: (r) => <span className="text-outline text-xs">{r.zone}</span> },
    { key: 'daily_demand_kg', header: 'Daily Demand', align: 'right', render: (r) => <span className="font-mono font-bold text-on-surface">{r.daily_demand_kg} kg</span> },
    { key: 'storage_capacity_kg', header: 'Capacity', align: 'right', render: (r) => <span className="font-mono text-outline">{r.storage_capacity_kg} kg</span> },
    { key: 'vulnerability_weight', header: 'Priority (w)', align: 'right', render: (r) => <span className="font-mono font-bold text-[#58B887]">{r.vulnerability_weight.toFixed(1)}x</span> },
    { key: 'is_verified', header: 'Verification', align: 'center', render: () => <StatusBadge status="VERIFIED" variant="nominal" /> },
  ];

  return (
    <div className="space-y-6">
      {/* Top Banner */}
      <div className="p-4 rounded bg-surface-container-low border border-surface-variant flex flex-col lg:flex-row lg:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2 flex-wrap">
            <h1 className="font-display text-xl font-bold tracking-tight uppercase text-on-surface">
              NGO Partner Directory &amp; Welfare Registry
            </h1>
            <StatusBadge status="8 VERIFIED HUBS" variant="nominal" />
            <span className="font-mono text-[11px] text-outline px-2 py-0.5 bg-surface-container rounded border border-surface-variant">
              SRM CHENNAI ZONE
            </span>
          </div>
          <p className="font-body text-xs text-outline mt-1 max-w-2xl">
            Partner shelters, child welfare missions, old-age care homes, and community kitchens registered with PAPS 2.0 vulnerability weights.
          </p>
        </div>
      </div>

      {/* KPI Pods */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
        <MetricTile label="Registered Shelters" value="8" unit="NGOs" subtext="100% active & verified" icon="home" />
        <MetricTile label="Total Daily Demand" value="945" unit="kg/day" subtext="Across Chennai corridor" icon="group" />
        <MetricTile label="Total Cold Storage" value="1,500" unit="kg" subtext="Aggregated recipient capacity" icon="warehouse" highlight />
        <MetricTile label="Mean Vulnerability Weight" value="1.8x" subtext="PAPS 2.0 prioritized allocation" icon="star" trend="EQUITABLE" trendType="positive" />
      </div>

      {/* Directory Table */}
      <TelemetryTable
        title="Verified NGO Network Hubs"
        subtitle="Click any shelter row to inspect profile, storage constraints, and allocation history."
        columns={columns}
        data={ngos}
        keyField="ngo_id"
        onRowClick={(row) => setSelectedNGO(row)}
      />

      {/* Detail NGO Profile Modal */}
      {selectedNGO && (
        <div
          className="fixed inset-0 z-50 bg-black/80 flex items-center justify-center p-4 backdrop-blur-sm"
          onClick={() => setSelectedNGO(null)}
        >
          <div
            className="w-full max-w-lg bg-surface-container border border-primary-container rounded p-5 space-y-4 shadow-2xl"
            onClick={(e) => e.stopPropagation()}
          >
            <div className="flex items-center justify-between pb-3 border-b border-surface-variant">
              <div>
                <span className="font-mono text-xs text-primary font-bold">{selectedNGO.ngo_id}</span>
                <h3 className="font-display text-base font-bold text-on-surface uppercase">{selectedNGO.name}</h3>
              </div>
              <button onClick={() => setSelectedNGO(null)} className="text-outline hover:text-white">
                <span className="material-symbols-outlined text-lg">close</span>
              </button>
            </div>

            <div className="grid grid-cols-2 gap-3 text-xs font-mono">
              <div className="p-2.5 bg-surface-container-low rounded border border-surface-variant">
                <span className="text-outline uppercase text-[10px] block">Zone</span>
                <span className="text-sm font-bold text-on-surface">{selectedNGO.zone}</span>
              </div>
              <div className="p-2.5 bg-surface-container-low rounded border border-surface-variant">
                <span className="text-outline uppercase text-[10px] block">Vulnerability Weight (w)</span>
                <span className="text-sm font-bold text-[#58B887]">{selectedNGO.vulnerability_weight.toFixed(1)}x</span>
              </div>
              <div className="p-2.5 bg-surface-container-low rounded border border-surface-variant">
                <span className="text-outline uppercase text-[10px] block">Daily Food Need</span>
                <span className="text-sm font-bold text-on-surface">{selectedNGO.daily_demand_kg} kg/day</span>
              </div>
              <div className="p-2.5 bg-surface-container-low rounded border border-surface-variant">
                <span className="text-outline uppercase text-[10px] block">Max Storage Capacity</span>
                <span className="text-sm font-bold text-on-surface">{selectedNGO.storage_capacity_kg} kg</span>
              </div>
            </div>

            <div className="p-3 bg-surface-container-low rounded border border-surface-variant text-xs space-y-1.5 font-mono">
              <span className="text-outline text-[10px] uppercase block">Accepted Categories:</span>
              <div className="flex gap-1.5 flex-wrap">
                {selectedNGO.accepted_categories.map((c) => (
                  <span key={c} className="px-2 py-0.5 rounded bg-surface-container text-on-surface border border-surface-variant text-[11px]">
                    {c}
                  </span>
                ))}
              </div>
            </div>

            <div className="pt-2 border-t border-surface-variant flex items-center justify-between text-xs font-mono">
              <StatusBadge status="ACTIVE ALLOCATIONS INCLUDED" variant="nominal" />
              <button
                onClick={() => setSelectedNGO(null)}
                className="h-8 px-4 bg-surface-container hover:bg-surface-container-high text-white font-display text-xs uppercase font-bold rounded border border-surface-variant"
              >
                Close Inspector
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

