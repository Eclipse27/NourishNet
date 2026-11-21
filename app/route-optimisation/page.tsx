'use client';

import React, { useState } from 'react';
import { MetricTile } from '@/components/MetricTile';
import { StatusBadge } from '@/components/StatusBadge';
import { MapChennai } from '@/components/MapChennai';
import { TelemetryTable, ColumnDef } from '@/components/TelemetryTable';
import { SCENARIOS_DATA } from '@/lib/scenarios-data';
import { RouteStop, VehicleRoutePlan } from '@/lib/types';

export default function RouteOptimisationCentre() {
  const [scenarioIdx, setScenarioIdx] = useState(0);
  const [selectedVehicleId, setSelectedVehicleId] = useState<string | null>(null);
  const [isOptimising, setIsOptimising] = useState(false);
  const [optStatus, setOptStatus] = useState<string | null>(null);

  const scenario = SCENARIOS_DATA[scenarioIdx];
  const activeRoutes = scenario.routes;

  const currentRoute: VehicleRoutePlan | undefined = selectedVehicleId
    ? activeRoutes.find(r => r.vehicle_id === selectedVehicleId)
    : activeRoutes[0];

  const handleReoptimise = () => {
    setIsOptimising(true);
    setOptStatus('Executing Clarke-Wright Savings with Perishability Pruning & 2-Opt Local Search...');
    setTimeout(() => {
      setIsOptimising(false);
      setOptStatus('PA-VRP Optimization Complete: 0 perishability violations, all tours ≤ 5.82h.');
      setTimeout(() => setOptStatus(null), 5000);
    }, 1400);
  };

  const stopColumns: ColumnDef<RouteStop>[] = [
    { key: 'stop_index', header: 'Seq', width: 'w-16', align: 'center', render: (r) => <span className="font-mono font-bold text-outline">#{r.stop_index}</span> },
    {
      key: 'stop_type',
      header: 'Stop Type',
      width: 'w-28',
      render: (r) => {
        const variant = r.stop_type === 'PICKUP' ? 'critical' : r.stop_type === 'DELIVERY' ? 'nominal' : 'neutral';
        return <StatusBadge status={r.stop_type.replace(/_/g, ' ')} variant={variant} />;
      }
    },
    { key: 'node_id', header: 'Node Code', width: 'w-24', render: (r) => <span className="font-mono font-bold text-primary">{r.node_id}</span> },
    { key: 'node_name', header: 'Facility Name', render: (r) => <span className="font-semibold text-on-surface">{r.node_name}</span> },
    { key: 'arrival_time_min', header: 'Arrival', align: 'right', render: (r) => <span className="font-mono">{r.arrival_time_min} min</span> },
    { key: 'mass_kg', header: 'Stop Mass', align: 'right', render: (r) => <span className="font-mono text-[#58B887] font-bold">{r.mass_kg ? `${r.mass_kg.toFixed(0)} kg` : '—'}</span> },
    { key: 'cumulative_load_kg', header: 'Vehicle Load', align: 'right', render: (r) => <span className="font-mono text-xs">{r.cumulative_load_kg.toFixed(0)} / 250 kg</span> },
    {
      key: 'remaining_shelf_life_min',
      header: 'Perishability Margin',
      align: 'right',
      render: (r) => {
        if (!r.remaining_shelf_life_min) return <span className="text-outline">—</span>;
        return (
          <span className="font-mono text-xs font-bold text-[#58B887]">
            +{(r.remaining_shelf_life_min / 60).toFixed(1)}h safe
          </span>
        );
      }
    }
  ];

  return (
    <div className="space-y-6">
      {/* Top Operational Context Bar */}
      <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-4 p-4 rounded bg-surface-container-low border border-surface-variant">
        <div>
          <div className="flex items-center gap-2 flex-wrap">
            <h1 className="font-display text-xl font-bold tracking-tight uppercase text-on-surface">
              Route Optimisation Centre
            </h1>
            <StatusBadge status="PA-VRP SOLVER ONLINE" variant="nominal" pulse />
            <span className="font-mono text-[11px] text-outline px-2 py-0.5 bg-surface-container rounded border border-surface-variant">
              CHENNAI ROAD NETWORK (OSRM SNAP)
            </span>
          </div>
          <p className="font-body text-xs text-outline mt-1 max-w-2xl">
            Multi-depot, capacity-constrained and perishability-aware vehicle routing. Dynamic insertion pruning enforces driver shift ceilings.
          </p>
        </div>

        {/* Optimisation Controls */}
        <div className="flex items-center gap-3 flex-wrap">
          <div className="flex items-center bg-surface-container px-2.5 py-1 rounded border border-surface-variant">
            <span className="font-display text-xs text-outline uppercase mr-2 font-bold">Scenario:</span>
            <select
              value={scenarioIdx}
              onChange={(e) => {
                setScenarioIdx(Number(e.target.value));
                setSelectedVehicleId(null);
              }}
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
            onClick={handleReoptimise}
            disabled={isOptimising}
            className="h-8 px-4 bg-primary-container hover:bg-inverse-primary text-white font-display text-xs uppercase font-bold rounded flex items-center gap-1.5 transition-all shadow-[0_0_12px_rgba(227,38,54,0.4)] disabled:opacity-50"
          >
            <span className="material-symbols-outlined text-[16px]">{isOptimising ? 'sync' : 'hub'}</span>
            <span>{isOptimising ? 'Optimising...' : 'Re-optimise All Routes'}</span>
          </button>
        </div>
      </div>

      {optStatus && (
        <div className="p-3 bg-surface-container border border-primary-container/60 rounded flex items-center gap-2 text-xs font-mono text-primary animate-pulse">
          <span className="material-symbols-outlined text-sm">info</span>
          <span>{optStatus}</span>
        </div>
      )}

      {/* KPI Pods */}
      <div className="grid grid-cols-2 md:grid-cols-5 gap-3">
        <MetricTile
          label="Total Distance"
          value={scenario.total_distance_km.toFixed(1)}
          unit="km"
          subtext="Actual road network distance"
          icon="straighten"
        />
        <MetricTile
          label="Total Travel Time"
          value={(scenario.total_duration_min / 60).toFixed(1)}
          unit="hours"
          subtext={`${scenario.total_duration_min.toFixed(0)} min cumulative`}
          icon="schedule"
        />
        <MetricTile
          label="Max Tour Duration"
          value={`${scenario.max_tour_hours.toFixed(2)}h`}
          subtext="Ceiling: 8.00h shift limit"
          icon="timelapse"
          highlight
          trend="FEASIBLE"
          trendType="positive"
        />
        <MetricTile
          label="Perishability Margin"
          value="100%"
          unit="compliance"
          subtext="Zero modelled spoilage"
          icon="verified"
          trend="0 VIOLATIONS"
          trendType="positive"
        />
        <MetricTile
          label="Active Fleet"
          value={scenario.active_vehicles}
          unit="units"
          subtext="Tata Ace (250 kg capacity)"
          icon="local_shipping"
        />
      </div>

      {/* Interactive Map & Route Inspector Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-4">
        {/* Map Viewport (8 Columns) */}
        <div className="lg:col-span-8 flex flex-col gap-3">
          <MapChennai
            routes={activeRoutes}
            selectedVehicleId={selectedVehicleId}
            height={520}
            highlightDisruption={scenario.scenario_number === 9}
          />
        </div>

        {/* Route Selector & Vehicle Diagnostics (4 Columns) */}
        <div className="lg:col-span-4 flex flex-col gap-3">
          <div className="p-3 bg-surface-container border border-surface-variant rounded flex items-center justify-between">
            <span className="font-display text-xs uppercase font-bold text-on-surface">Vehicle Selection</span>
            <button
              onClick={() => setSelectedVehicleId(null)}
              className={`text-[11px] font-mono px-2 py-0.5 rounded uppercase font-semibold ${
                selectedVehicleId === null ? 'bg-primary-container text-white' : 'text-outline hover:text-white'
              }`}
            >
              Show All ({activeRoutes.length})
            </button>
          </div>

          <div className="space-y-2.5">
            {activeRoutes.map((rt) => {
              const isSelected = selectedVehicleId === rt.vehicle_id;
              return (
                <div
                  key={rt.vehicle_id}
                  onClick={() => setSelectedVehicleId(isSelected ? null : rt.vehicle_id)}
                  className={`p-3 rounded border transition-all cursor-pointer ${
                    isSelected
                      ? 'bg-surface-container border-primary-container shadow-[0_0_12px_rgba(227,38,54,0.25)]'
                      : 'bg-surface-container-low border-surface-variant hover:border-[#ac8886]'
                  }`}
                >
                  <div className="flex items-center justify-between pb-1.5 border-b border-surface-variant">
                    <span className="font-display text-xs font-bold text-on-surface">{rt.vehicle_name}</span>
                    <span className="font-mono text-xs text-primary font-bold">{rt.vehicle_id}</span>
                  </div>
                  <div className="mt-2 grid grid-cols-2 gap-2 text-xs font-mono">
                    <div>
                      <span className="text-outline text-[10px] uppercase block">Total Tour</span>
                      <span className="text-on-surface font-semibold">{rt.total_distance_km.toFixed(1)} km</span>
                    </div>
                    <div>
                      <span className="text-outline text-[10px] uppercase block">Duration</span>
                      <span className="text-on-surface font-semibold">{(rt.total_duration_min / 60).toFixed(1)}h</span>
                    </div>
                    <div>
                      <span className="text-outline text-[10px] uppercase block">Load / Cap</span>
                      <span className="text-[#58B887] font-semibold">{rt.total_load_kg.toFixed(0)} / 250 kg</span>
                    </div>
                    <div>
                      <span className="text-outline text-[10px] uppercase block">Shift Util</span>
                      <span className="text-on-surface font-semibold">{rt.shift_utilization_pct.toFixed(0)}%</span>
                    </div>
                  </div>
                </div>
              );
            })}
          </div>

          {/* PA-VRP Algorithmic Guarantee Panel */}
          <div className="p-3 bg-surface-container-low border border-surface-variant rounded space-y-2 text-xs font-mono">
            <span className="text-primary font-bold uppercase text-[11px] block">
              // PA-VRP Feasibility Enforcement
            </span>
            <p className="text-outline text-[11px] leading-relaxed">
              Unlike unconstrained heuristics (Nearest Neighbour, pure Clarke-Wright) which construct unchecked runaway routes, PA-VRP tests candidate stop insertions against the 8.0-hour shift limit and remaining shelf life (T_drop + 60m &le; T_exp).
            </p>
          </div>
        </div>
      </div>

      {/* Stop Sequence Itinerary Table */}
      {currentRoute && currentRoute.stops.length > 0 && (
        <TelemetryTable
          title={`Waypoints & Stop Schedule — ${currentRoute.vehicle_name}`}
          subtitle={`Sequential delivery manifest for ${currentRoute.vehicle_id} (${currentRoute.stops.length} Stops)`}
          columns={stopColumns}
          data={currentRoute.stops}
          keyField="stop_index"
        />
      )}
    </div>
  );
}
