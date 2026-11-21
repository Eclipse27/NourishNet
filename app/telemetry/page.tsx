'use client';

import React from 'react';
import { MetricTile } from '@/components/MetricTile';
import { StatusBadge } from '@/components/StatusBadge';

export default function ObsidianTelemetry() {
  return (
    <div className="space-y-6">
      {/* Top Banner */}
      <div className="p-4 rounded bg-surface-container-low border border-surface-variant flex flex-col lg:flex-row lg:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2 flex-wrap">
            <h1 className="font-display text-xl font-bold tracking-tight uppercase text-on-surface">
              Obsidian Telemetry Console
            </h1>
            <StatusBadge status="DESIGN SYSTEM SPEC" variant="critical" />
            <span className="font-mono text-[11px] text-outline px-2 py-0.5 bg-surface-container rounded border border-surface-variant">
              STITCH ASSET: 5a94a1dad5c34d9386e07a77fbc2bc68
            </span>
          </div>
          <p className="font-body text-xs text-outline mt-1 max-w-2xl">
            Foundational design system, typography tokens, component specifications, and hardware runtime telemetry.
          </p>
        </div>

        <div className="font-mono text-xs text-[#58B887]">
          ESTABLISHED FIDELITY // 100% SPEC COMPLIANT
        </div>
      </div>

      {/* Hardware Telemetry Strip */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
        <MetricTile label="Hardware Architecture" value="Intel i5" subtext="16 GB RAM • Local CPU execution" icon="memory" />
        <MetricTile label="Budget Expenditure" value="₹0.00" subtext="100% Free Open-Source Stack" icon="payments" highlight trend="ZERO BUDGET" trendType="positive" />
        <MetricTile label="Deterministic Seed" value="42" subtext="Reproducible research executions" icon="pin" />
        <MetricTile label="Max Process Workers" value="2" subtext="CPU safety limit strictly observed" icon="speed" />
      </div>

      {/* Design System Surfaces & Color Hierarchy */}
      <div className="p-4 rounded bg-surface-container border border-surface-variant space-y-4">
        <div className="flex items-center justify-between pb-2 border-b border-surface-variant">
          <h2 className="font-display text-sm uppercase font-bold text-on-surface">
            Surface Luminosity Tiers (Stacked Blackout Palette)
          </h2>
          <span className="font-mono text-xs text-outline">Obsidian &amp; Crimson</span>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-3 font-mono text-xs">
          <div className="p-3 rounded border border-surface-variant bg-[#090A0C]">
            <span className="text-[10px] text-outline uppercase block">Tier 0: Root Void</span>
            <span className="text-on-surface font-bold">#090A0C</span>
            <span className="text-[10px] text-outline block mt-1">Global canvas base</span>
          </div>
          <div className="p-3 rounded border border-surface-variant bg-[#111317]">
            <span className="text-[10px] text-outline uppercase block">Tier 1: Surface Low</span>
            <span className="text-on-surface font-bold">#111317</span>
            <span className="text-[10px] text-outline block mt-1">Headers &amp; sidebars</span>
          </div>
          <div className="p-3 rounded border border-surface-variant bg-[#181B20]">
            <span className="text-[10px] text-outline uppercase block">Tier 2: Workstation</span>
            <span className="text-on-surface font-bold">#181B20</span>
            <span className="text-[10px] text-outline block mt-1">Data cards &amp; tables</span>
          </div>
          <div className="p-3 rounded border border-surface-variant bg-[#22262D]">
            <span className="text-[10px] text-outline uppercase block">Tier 3: Elevated</span>
            <span className="text-on-surface font-bold">#22262D</span>
            <span className="text-[10px] text-outline block mt-1">Hover states &amp; modals</span>
          </div>
          <div className="p-3 rounded border border-primary-container bg-primary-container text-white">
            <span className="text-[10px] uppercase block opacity-80">Primary Tactical</span>
            <span className="font-bold">#E32636</span>
            <span className="text-[10px] block mt-1 opacity-90">Live beacons &amp; actions</span>
          </div>
        </div>
      </div>

      {/* Typography Tokens & Numerical Display */}
      <div className="p-4 rounded bg-surface-container border border-surface-variant space-y-4">
        <div className="flex items-center justify-between pb-2 border-b border-surface-variant">
          <h2 className="font-display text-sm uppercase font-bold text-on-surface">
            Typography Architecture (Space Grotesk + Inter + JetBrains Mono)
          </h2>
          <span className="font-mono text-xs text-outline">Tabular Numerals</span>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div className="p-3 rounded bg-surface-container-low border border-surface-variant space-y-1">
            <span className="font-mono text-[10px] text-outline uppercase block">Display / Structural Headers</span>
            <h3 className="font-display text-base font-bold text-on-surface">Space Grotesk</h3>
            <p className="text-xs text-outline">Used for module titles, unit designations, and dashboard anchors.</p>
          </div>
          <div className="p-3 rounded bg-surface-container-low border border-surface-variant space-y-1">
            <span className="font-mono text-[10px] text-outline uppercase block">Operational Body</span>
            <h3 className="font-body text-base font-semibold text-on-surface">Inter</h3>
            <p className="text-xs text-outline">Standard neutral grotesque typography for inputs, tables, and dialogs.</p>
          </div>
          <div className="p-3 rounded bg-surface-container-low border border-surface-variant space-y-1">
            <span className="font-mono text-[10px] text-outline uppercase block">Telemetry &amp; Coordinates</span>
            <h3 className="font-mono text-base font-bold text-primary">JetBrains Mono</h3>
            <p className="text-xs text-outline">Tabular numbers preventing jitter during live real-time data streaming.</p>
          </div>
        </div>
      </div>

      {/* Interactive Component Library Playground */}
      <div className="p-4 rounded bg-surface-container border border-surface-variant space-y-4">
        <div className="flex items-center justify-between pb-2 border-b border-surface-variant">
          <h2 className="font-display text-sm uppercase font-bold text-on-surface">
            Component System Showcase
          </h2>
          <span className="font-mono text-xs text-outline">Atomic Elements</span>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {/* Action Buttons */}
          <div className="space-y-3">
            <span className="font-mono text-xs text-outline uppercase block">Action Buttons:</span>
            <div className="flex items-center gap-2 flex-wrap">
              <button className="h-8 px-4 bg-primary-container hover:bg-inverse-primary text-white font-display text-xs uppercase font-bold rounded shadow-[0_0_12px_rgba(227,38,54,0.4)]">
                Primary Tactical
              </button>
              <button className="h-8 px-4 bg-surface-container hover:bg-surface-container-high text-on-surface border border-surface-variant font-display text-xs uppercase font-bold rounded">
                Secondary Industrial
              </button>
              <button className="h-8 px-4 bg-transparent border border-primary-container text-primary font-display text-xs uppercase font-bold rounded hover:bg-primary-container/10">
                Destructive / Alert
              </button>
            </div>
          </div>

          {/* Status Chips */}
          <div className="space-y-3">
            <span className="font-mono text-xs text-outline uppercase block">Status Chips:</span>
            <div className="flex items-center gap-2 flex-wrap">
              <StatusBadge status="NOMINAL VERIFIED" variant="nominal" />
              <StatusBadge status="EXPIRY WARNING" variant="warning" />
              <StatusBadge status="CRITICAL DIVERSE" variant="critical" pulse />
              <StatusBadge status="STANDBY" variant="neutral" />
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

