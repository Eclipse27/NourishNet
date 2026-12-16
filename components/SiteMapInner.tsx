'use client';
// Leaflet map of the 17 sites with optional vehicle routes.
// Tiles: OpenStreetMap (keyless, attribution required). Route lines are straight
// segments between stops by default; "road geometry" asks the public OSRM demo
// server for the driven path and falls back to straight segments on any error.
import 'leaflet/dist/leaflet.css';
import L from 'leaflet';
import { useEffect, useMemo, useState } from 'react';
import { MapContainer, Marker, Polyline, TileLayer, Tooltip, useMap } from 'react-leaflet';
import type { Route, Site } from '@/lib/types';

import { ROUTE_COLORS } from './routeColors';

function pinIcon(site: Site, highlight: boolean) {
  const isNgo = site.type === 'recipient';
  const bg = site.type === 'depot' ? '#111418' : isNgo ? '#0F766E' : '#FFFFFF';
  const fg = site.type === 'donor' ? '#111418' : '#FFFFFF';
  const size = site.type === 'depot' ? 30 : 26;
  return L.divIcon({
    className: '',
    html: `<div class="nn-pin" style="width:${size}px;height:${size}px;background:${bg};color:${fg};border-radius:${isNgo ? '50%' : '0'};${highlight ? 'box-shadow:0 0 0 3px #E8590C;' : ''}">${site.code === 'DEPOT' ? 'DP' : site.code}</div>`,
    iconSize: [size, size],
    iconAnchor: [size / 2, size / 2],
  });
}

function Fit({ points }: { points: [number, number][] }) {
  const map = useMap();
  useEffect(() => {
    if (points.length) map.fitBounds(L.latLngBounds(points).pad(0.08));
  }, [map, points]);
  return null;
}

async function osrmGeometry(stops: [number, number][], signal: AbortSignal): Promise<[number, number][] | null> {
  if (stops.length < 2) return null;
  const coords = stops.map(([lat, lon]) => `${lon},${lat}`).join(';');
  const base = process.env.NEXT_PUBLIC_OSRM_URL || 'https://router.project-osrm.org';
  const r = await fetch(`${base}/route/v1/driving/${coords}?overview=full&geometries=geojson`, { signal });
  if (!r.ok) return null;
  const j = await r.json();
  const line = j?.routes?.[0]?.geometry?.coordinates as [number, number][] | undefined;
  return line ? line.map(([lon, lat]) => [lat, lon]) : null;
}

export default function SiteMapInner({ sites, routes = [], highlight = [], height = 460, roadGeometry = false,
  activeVehicle, onGeometryStatus }: {
  sites: Site[]; routes?: Route[]; highlight?: string[]; height?: number; roadGeometry?: boolean;
  activeVehicle?: string; onGeometryStatus?: (s: string) => void;
}) {
  const [geo, setGeo] = useState<Record<string, [number, number][]>>({});
  const points = useMemo(() => sites.map((s) => [s.lat, s.lon] as [number, number]), [sites]);

  useEffect(() => {
    if (!roadGeometry || routes.length === 0) { setGeo({}); onGeometryStatus?.('straight'); return; }
    const ctl = new AbortController();
    onGeometryStatus?.('loading');
    Promise.all(routes.map(async (r) => {
      try { return [r.vehicle_id, await osrmGeometry(r.stops.map((s) => [s.lat, s.lon]), ctl.signal)] as const; }
      catch { return [r.vehicle_id, null] as const; }
    })).then((res) => {
      const ok = Object.fromEntries(res.filter(([, g]) => g).map(([k, g]) => [k, g!]));
      setGeo(ok);
      onGeometryStatus?.(Object.keys(ok).length === routes.length ? 'road' : Object.keys(ok).length ? 'partial' : 'failed');
    });
    return () => ctl.abort();
  }, [roadGeometry, routes, onGeometryStatus]);

  return (
    <div style={{ height }} className="border border-rule">
      <MapContainer center={[12.86, 80.08]} zoom={11} style={{ height: '100%', width: '100%' }} scrollWheelZoom={false}>
        <TileLayer
          attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
          url="https://tile.openstreetmap.org/{z}/{x}/{y}.png" maxZoom={19} />
        <Fit points={points} />
        {routes.map((r, i) => {
          const dim = activeVehicle && activeVehicle !== r.vehicle_id;
          const line = geo[r.vehicle_id] || r.stops.map((s) => [s.lat, s.lon] as [number, number]);
          return (
            <Polyline key={r.vehicle_id} positions={line}
              pathOptions={{ color: ROUTE_COLORS[i % ROUTE_COLORS.length], weight: dim ? 2 : 4, opacity: dim ? 0.25 : 0.9,
                dashArray: geo[r.vehicle_id] ? undefined : '6 6' }}>
              <Tooltip sticky>{r.code}: {r.distance_km.toFixed(1)} km, {Math.round(r.duration_min)} min</Tooltip>
            </Polyline>
          );
        })}
        {sites.map((s) => (
          <Marker key={s.node_id} position={[s.lat, s.lon]} icon={pinIcon(s, highlight.includes(s.node_id))}
            title={`${s.code} · ${s.label}`} alt={`${s.code} ${s.label}`}>
            <Tooltip direction="top" offset={[0, -12]}>
              <strong>{s.code}</strong> · {s.label}<br />{s.type === 'recipient' ? 'NGO' : s.type} · {s.zone}
            </Tooltip>
          </Marker>
        ))}
      </MapContainer>
    </div>
  );
}
