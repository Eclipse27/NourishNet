'use client';

import React, { useState } from 'react';
import { CHENNAI_NODES, CHENNAI_NODE_LIST, CHENNAI_BBOX } from '@/lib/chennai-data';
import { ChennaiNode, VehicleRoutePlan } from '@/lib/types';

interface MapChennaiProps {
  routes?: VehicleRoutePlan[];
  selectedVehicleId?: string | null;
  onSelectNode?: (node: ChennaiNode) => void;
  height?: number;
  highlightDisruption?: boolean;
}

export const MapChennai: React.FC<MapChennaiProps> = ({
  routes = [],
  selectedVehicleId = null,
  onSelectNode,
  height = 540,
  highlightDisruption = false,
}) => {
  const [hoveredNode, setHoveredNode] = useState<ChennaiNode | null>(null);
  const [activeLayer, setActiveLayer] = useState<'all' | 'depot' | 'donors' | 'ngos'>('all');

  // Convert lat/lon to SVG coordinate space
  // Chennai bounding box: lat 12.68 to 13.02, lon 79.96 to 80.22
  const mapWidth = 900;
  const mapHeight = height;
  const padding = 50;

  const project = (lat: number, lon: number): [number, number] => {
    const x = padding + ((lon - CHENNAI_BBOX.minLon) / (CHENNAI_BBOX.maxLon - CHENNAI_BBOX.minLon)) * (mapWidth - 2 * padding);
    // Invert y because lat increases northward while SVG y increases downward
    const y = padding + ((CHENNAI_BBOX.maxLat - lat) / (CHENNAI_BBOX.maxLat - CHENNAI_BBOX.minLat)) * (mapHeight - 2 * padding);
    return [x, y];
  };

  const routeColors = ['#E32636', '#25A99A', '#E8A943', '#58B887'];

  return (
    <div className="relative w-full rounded border border-surface-variant bg-surface-container-lowest overflow-hidden flex flex-col">
      {/* Top Map Control Bar */}
      <div className="h-10 px-3 bg-surface-container-low border-b border-surface-variant flex items-center justify-between z-10">
        <div className="flex items-center gap-2">
          <span className="w-2 h-2 rounded-full bg-primary-container animate-pulse" />
          <span className="font-display text-xs uppercase tracking-wider text-on-surface font-bold">
            Chennai Metro GST Corridor // Real-Time Network Vector
          </span>
          <span className="font-mono text-[10px] text-outline px-1.5 py-0.5 rounded bg-surface-container border border-surface-variant hidden md:inline">
            17 Verified Nodes
          </span>
        </div>

        {/* Layer Filters */}
        <div className="flex items-center gap-1 font-mono text-[11px]">
          <button
            onClick={() => setActiveLayer('all')}
            className={`px-2 py-0.5 rounded uppercase font-semibold transition-colors ${
              activeLayer === 'all'
                ? 'bg-surface-container-high text-on-surface border border-outline'
                : 'text-outline hover:text-on-surface'
            }`}
          >
            All
          </button>
          <button
            onClick={() => setActiveLayer('donors')}
            className={`px-2 py-0.5 rounded uppercase font-semibold transition-colors ${
              activeLayer === 'donors'
                ? 'bg-primary-container/20 text-primary border border-primary-container'
                : 'text-outline hover:text-on-surface'
            }`}
          >
            Donors (8)
          </button>
          <button
            onClick={() => setActiveLayer('ngos')}
            className={`px-2 py-0.5 rounded uppercase font-semibold transition-colors ${
              activeLayer === 'ngos'
                ? 'bg-[#58B887]/20 text-[#58B887] border border-[#58B887]'
                : 'text-outline hover:text-on-surface'
            }`}
          >
            NGOs (8)
          </button>
        </div>
      </div>

      {/* SVG Vector Canvas */}
      <div className="relative w-full flex-1 tactical-grid" style={{ minHeight: `${height}px` }}>
        <svg
          viewBox={`0 0 ${mapWidth} ${mapHeight}`}
          className="w-full h-full select-none"
          preserveAspectRatio="xMidYMid meet"
        >
          <defs>
            {/* Grid pattern */}
            <pattern id="smallGrid" width="20" height="20" patternUnits="userSpaceOnUse">
              <path d="M 20 0 L 0 0 0 20" fill="none" stroke="rgba(255, 255, 255, 0.04)" strokeWidth="0.5" />
            </pattern>
            {/* Arrow marker for route vectors */}
            <marker id="arrow" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
              <path d="M 0 0 L 10 5 L 0 10 z" fill="#E32636" opacity="0.8" />
            </marker>
          </defs>

          <rect width="100%" height="100%" fill="url(#smallGrid)" />

          {/* Primary GST Corridor Arterial Guide Line (Chengalpattu -> St. Thomas Mount) */}
          {(() => {
            const pStart = project(12.7001, 79.9864); // Chengalpattu
            const pEnd = project(13.0038, 80.1942);   // St. Thomas Mount
            return (
              <line
                x1={pStart[0]}
                y1={pStart[1]}
                x2={pEnd[0]}
                y2={pEnd[1]}
                stroke="#333539"
                strokeWidth="2"
                strokeDasharray="4 4"
                opacity="0.6"
              />
            );
          })()}

          {/* Disrupted Road Segment Visualizer (Guduvanchery to Tambaram) */}
          {highlightDisruption && (() => {
            const pGudu = project(CHENNAI_NODES.DON_04.lat, CHENNAI_NODES.DON_04.lon);
            const pTamb = project(CHENNAI_NODES.DON_05.lat, CHENNAI_NODES.DON_05.lon);
            return (
              <g>
                <line
                  x1={pGudu[0]}
                  y1={pGudu[1]}
                  x2={pTamb[0]}
                  y2={pTamb[1]}
                  stroke="#E32636"
                  strokeWidth="4"
                  strokeDasharray="6 3"
                  className="animate-pulse"
                />
                <circle cx={(pGudu[0] + pTamb[0]) / 2} cy={(pGudu[1] + pTamb[1]) / 2} r="10" fill="#93000a" stroke="#E32636" strokeWidth="1.5" />
                <text
                  x={(pGudu[0] + pTamb[0]) / 2 + 14}
                  y={(pGudu[1] + pTamb[1]) / 2 + 4}
                  fill="#ffb4ab"
                  fontSize="10"
                  fontFamily="Space Grotesk"
                  fontWeight="bold"
                >
                  NH45 BLOCKAGE
                </text>
              </g>
            );
          })()}

          {/* Vehicle Route Polylines */}
          {routes.map((route, rIdx) => {
            if (selectedVehicleId && route.vehicle_id !== selectedVehicleId) {
              return null;
            }
            if (!route.stops || route.stops.length < 2) return null;

            const strokeColor = routeColors[rIdx % routeColors.length];
            const points = route.stops.map(s => project(s.lat, s.lon));
            const pathData = points.reduce((acc, curr, idx) => {
              return idx === 0 ? `M ${curr[0]} ${curr[1]}` : `${acc} L ${curr[0]} ${curr[1]}`;
            }, '');

            return (
              <g key={route.vehicle_id} className="transition-all duration-300">
                {/* Route Glow */}
                <path
                  d={pathData}
                  fill="none"
                  stroke={strokeColor}
                  strokeWidth="4"
                  opacity="0.25"
                />
                {/* Crisp Route Vector */}
                <path
                  d={pathData}
                  fill="none"
                  stroke={strokeColor}
                  strokeWidth="2"
                  strokeLinejoin="round"
                  strokeLinecap="round"
                  markerMid="url(#arrow)"
                />
              </g>
            );
          })}

          {/* Node Markers */}
          {CHENNAI_NODE_LIST.map((node) => {
            if (activeLayer === 'donors' && node.node_type !== 'donor') return null;
            if (activeLayer === 'ngos' && node.node_type !== 'recipient') return null;
            if (activeLayer === 'depot' && node.node_type !== 'depot') return null;

            const [cx, cy] = project(node.lat, node.lon);
            const isHovered = hoveredNode?.node_id === node.node_id;

            return (
              <g
                key={node.node_id}
                className="cursor-pointer transition-transform duration-150"
                onMouseEnter={() => setHoveredNode(node)}
                onMouseLeave={() => setHoveredNode(null)}
                onClick={() => onSelectNode && onSelectNode(node)}
              >
                {/* Depot: Central Hub Diamond */}
                {node.node_type === 'depot' && (
                  <g>
                    <rect
                      x={cx - 10}
                      y={cy - 10}
                      width="20"
                      height="20"
                      transform={`rotate(45 ${cx} ${cy})`}
                      fill="#e32636"
                      stroke="#ffdad7"
                      strokeWidth="2"
                      className="shadow-lg"
                    />
                    <text
                      x={cx}
                      y={cy + 22}
                      textAnchor="middle"
                      fill="#ffffff"
                      fontSize="10"
                      fontFamily="Space Grotesk"
                      fontWeight="bold"
                    >
                      HQ DEPOT
                    </text>
                  </g>
                )}

                {/* Donor Node: Amber/Crimson Circle */}
                {node.node_type === 'donor' && (
                  <g>
                    <circle
                      cx={cx}
                      cy={cy}
                      r={isHovered ? 9 : 6}
                      fill="#1e2024"
                      stroke="#ffb3af"
                      strokeWidth={isHovered ? 2.5 : 1.5}
                    />
                    <circle cx={cx} cy={cy} r={isHovered ? 4 : 2.5} fill="#e32636" />
                    <text
                      x={cx}
                      y={cy - 9}
                      textAnchor="middle"
                      fill="#e6bdba"
                      fontSize="9"
                      fontFamily="JetBrains Mono"
                      fontWeight="500"
                    >
                      {node.node_id}
                    </text>
                  </g>
                )}

                {/* Recipient / NGO Shelter Node: Green Rounded Target */}
                {node.node_type === 'recipient' && (
                  <g>
                    <rect
                      x={cx - 6}
                      y={cy - 6}
                      width="12"
                      height="12"
                      rx="3"
                      fill="#1e2024"
                      stroke="#58B887"
                      strokeWidth={isHovered ? 2.5 : 1.5}
                    />
                    <circle cx={cx} cy={cy} r={isHovered ? 3.5 : 2} fill="#58B887" />
                    <text
                      x={cx}
                      y={cy + 16}
                      textAnchor="middle"
                      fill="#58B887"
                      fontSize="9"
                      fontFamily="JetBrains Mono"
                      fontWeight="500"
                    >
                      {node.node_id}
                    </text>
                  </g>
                )}
              </g>
            );
          })}
        </svg>

        {/* Hover Inspector Tooltip */}
        {hoveredNode && (
          <div
            className="absolute top-4 right-4 z-20 w-72 p-3 bg-surface-container-high/95 backdrop-blur-md rounded border border-primary-container shadow-2xl pointer-events-none"
          >
            <div className="flex items-center justify-between pb-1.5 border-b border-surface-variant">
              <span className="font-mono text-[11px] font-bold text-primary">
                {hoveredNode.node_id}
              </span>
              <span className="font-mono text-[10px] uppercase text-outline px-1.5 py-0.5 rounded bg-surface-container">
                {hoveredNode.node_type}
              </span>
            </div>
            <div className="mt-2 text-xs font-semibold text-on-surface">
              {hoveredNode.name}
            </div>
            <div className="mt-1 font-mono text-[11px] text-outline flex items-center justify-between">
              <span>Zone: {hoveredNode.zone}</span>
              <span>Weight: {hoveredNode.priority_weight}x</span>
            </div>
            <div className="mt-1 font-mono text-[11px] text-outline">
              Coord: {hoveredNode.lat.toFixed(4)}°N, {hoveredNode.lon.toFixed(4)}°E
            </div>
            <div className="mt-2 pt-1.5 border-t border-surface-variant flex items-center justify-between text-xs">
              <span className="text-outline">Capacity:</span>
              <span className="font-mono font-bold text-on-surface">
                {hoveredNode.capacity_kg} kg
              </span>
            </div>
          </div>
        )}
      </div>

      {/* Bottom Map Legend */}
      <div className="px-3 py-2 bg-surface-container-lowest border-t border-surface-variant flex items-center justify-between text-[11px] font-mono text-outline flex-wrap gap-2">
        <div className="flex items-center gap-4">
          <div className="flex items-center gap-1.5">
            <span className="w-2.5 h-2.5 rounded-sm bg-primary-container rotate-45 inline-block" />
            <span>Central Depot (SRM Kattankulathur)</span>
          </div>
          <div className="flex items-center gap-1.5">
            <span className="w-2.5 h-2.5 rounded-full bg-primary inline-block" />
            <span>Food Donor Node (8)</span>
          </div>
          <div className="flex items-center gap-1.5">
            <span className="w-2.5 h-2.5 rounded-sm bg-[#58B887] inline-block" />
            <span>NGO Shelter (8)</span>
          </div>
        </div>
        <div className="text-[10px] text-outline-variant">
          GEOSPATIAL COORDINATES: CHENNAI SOUTH CORRIDOR (WGS 84)
        </div>
      </div>
    </div>
  );
};

