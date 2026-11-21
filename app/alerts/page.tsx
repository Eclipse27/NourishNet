'use client';

import React, { useState } from 'react';
import { MetricTile } from '@/components/MetricTile';
import { StatusBadge } from '@/components/StatusBadge';
import { TelemetryTable, ColumnDef } from '@/components/TelemetryTable';
import { SystemIncident } from '@/lib/types';

export default function AlertsIncidents() {
  const [incidents, setIncidents] = useState<SystemIncident[]>([
    {
      id: 'INC-2026-001',
      timestamp: '14:22 UTC',
      severity: 'CRITICAL',
      category: 'PERISHABILITY',
      title: 'Buffer Margin Compression: DON_03 Batch',
      description: 'Remaining shelf-life buffer compressed to 1.15h at stop REC_04. Routing sequence prioritized to prevent violation.',
      nodeId: 'DON_03',
      vehicleId: 'VEH_01',
      resolved: false,
    },
    {
      id: 'INC-2026-002',
      timestamp: '13:45 UTC',
      severity: 'WARNING',
      category: 'ROAD_DISRUPTION',
      title: 'NH45 Flyover Diversion Active (Scenario 9)',
      description: 'Vandalur outer bypass engaged to circumvent road congestion. Detour of +1.8 km incorporated into travel time.',
      nodeId: 'DON_04',
      vehicleId: 'VEH_02',
      resolved: false,
    },
    {
      id: 'INC-2026-003',
      timestamp: '12:10 UTC',
      severity: 'WARNING',
      category: 'STORAGE_CAPACITY',
      title: 'Recipient Capacity Warning: Udavum Karangal',
      description: 'Recipient shelter storage reached 85% capacity (187/220 kg). PAPS 2.0 dynamic capacity cap activated to prevent spoilage.',
      nodeId: 'REC_03',
      resolved: false,
    },
    {
      id: 'INC-2026-004',
      timestamp: '11:05 UTC',
      severity: 'INFO',
      category: 'SHIFT_LIMIT',
      title: 'Driver Shift Approaching 75% Window',
      description: 'Tata Ace 02 cumulative route elapsed 5.2h of 8.0h shift limit. Feasible completion guaranteed by PA-VRP insertion checks.',
      vehicleId: 'VEH_02',
      resolved: true,
    },
    {
      id: 'INC-2026-005',
      timestamp: '09:30 UTC',
      severity: 'INFO',
      category: 'PERISHABILITY',
      title: 'Refrigerated Cold-Chain Transshipment Logged',
      description: 'Temperature probe on VEH_01 verified constant 4.2°C for dairy and bakery consignments.',
      vehicleId: 'VEH_01',
      resolved: true,
    },
  ]);

  const [activeFilter, setActiveFilter] = useState<'ALL' | 'UNRESOLVED' | 'RESOLVED'>('ALL');

  const handleResolve = (id: string) => {
    setIncidents(
      incidents.map((inc) => (inc.id === id ? { ...inc, resolved: !inc.resolved } : inc))
    );
  };

  const filteredIncidents = incidents.filter((inc) => {
    if (activeFilter === 'UNRESOLVED') return !inc.resolved;
    if (activeFilter === 'RESOLVED') return inc.resolved;
    return true;
  });

  const columns: ColumnDef<SystemIncident>[] = [
    {
      key: 'severity',
      header: 'Severity',
      width: 'w-28',
      render: (r) => {
        const variant = r.severity === 'CRITICAL' ? 'critical' : r.severity === 'WARNING' ? 'warning' : 'neutral';
        return <StatusBadge status={r.severity} variant={variant} pulse={r.severity === 'CRITICAL' && !r.resolved} />;
      },
    },
    {
      key: 'id',
      header: 'Incident ID',
      width: 'w-32',
      render: (r) => <span className="font-mono text-primary font-bold">{r.id}</span>,
    },
    {
      key: 'title',
      header: 'Incident Title & Diagnostic Summary',
      render: (r) => (
        <div className="space-y-0.5">
          <span className="font-semibold text-on-surface text-xs block">{r.title}</span>
          <span className="text-outline text-[11px] block">{r.description}</span>
        </div>
      ),
    },
    {
      key: 'category',
      header: 'Category',
      render: (r) => <span className="font-mono text-xs">{r.category}</span>,
    },
    {
      key: 'timestamp',
      header: 'Timestamp',
      align: 'right',
      render: (r) => <span className="font-mono text-outline text-xs">{r.timestamp}</span>,
    },
    {
      key: 'resolved',
      header: 'Action',
      align: 'center',
      width: 'w-36',
      render: (r) => (
        <button
          onClick={(e) => {
            e.stopPropagation();
            handleResolve(r.id);
          }}
          className={`h-7 px-3 rounded font-display text-[11px] uppercase font-bold transition-colors ${
            r.resolved
              ? 'bg-surface-container text-[#58B887] border border-[#58B887]/40 hover:bg-[#58B887]/20'
              : 'bg-primary-container hover:bg-inverse-primary text-white shadow-sm'
          }`}
        >
          {r.resolved ? 'Acknowledge' : 'Resolve Incident'}
        </button>
      ),
    },
  ];

  return (
    <div className="space-y-6">
      {/* Top Banner */}
      <div className="p-4 rounded bg-surface-container-low border border-surface-variant flex flex-col lg:flex-row lg:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2 flex-wrap">
            <h1 className="font-display text-xl font-bold tracking-tight uppercase text-on-surface">
              Alerts &amp; Operational Incidents
            </h1>
            <StatusBadge status="ACTIVE WATCH" variant="critical" pulse />
            <span className="font-mono text-[11px] text-outline px-2 py-0.5 bg-surface-container rounded border border-surface-variant">
              TELEMETRY LOG
            </span>
          </div>
          <p className="font-body text-xs text-outline mt-1 max-w-2xl">
            Real-time monitoring of food perishability thresholds, driver shift windows, road network blockages, and capacity warnings.
          </p>
        </div>

        {/* Filter Switcher */}
        <div className="flex items-center gap-1.5 bg-surface-container p-1 rounded border border-surface-variant">
          {(['ALL', 'UNRESOLVED', 'RESOLVED'] as const).map((tab) => (
            <button
              key={tab}
              onClick={() => setActiveFilter(tab)}
              className={`px-3 py-1 rounded text-xs font-display uppercase font-bold transition-colors ${
                activeFilter === tab
                  ? 'bg-primary-container text-white'
                  : 'text-outline hover:text-white'
              }`}
            >
              {tab}
            </button>
          ))}
        </div>
      </div>

      {/* KPI Pods */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
        <MetricTile label="Total Incidents" value={incidents.length} subtext="Today's operating window" icon="warning" />
        <MetricTile label="Unresolved Alerts" value={incidents.filter((i) => !i.resolved).length} subtext="Requires supervisor review" icon="pending_actions" highlight />
        <MetricTile label="Perishability Alerts" value="2" subtext="All safely routed in time" icon="hourglass_empty" />
        <MetricTile label="Driver Shift Alerts" value="0 Breaches" subtext="All tours within 8 hours" icon="timelapse" trend="100% FEASIBLE" trendType="positive" />
      </div>

      {/* Incidents Table */}
      <TelemetryTable
        title="Active Operational Incident Registry"
        subtitle="Chronological log of alerts detected by the end-to-end telemetry pipeline."
        columns={columns}
        data={filteredIncidents}
        keyField="id"
      />
    </div>
  );
}

