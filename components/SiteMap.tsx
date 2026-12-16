'use client';
import dynamic from 'next/dynamic';

// Leaflet touches `window`, so the map renders on the client only.
const SiteMap = dynamic(() => import('./SiteMapInner'), {
  ssr: false,
  loading: () => <div className="border border-rule bg-well flex items-center justify-center cap" style={{ height: 460 }}>Loading map…</div>,
});
export default SiteMap;
export { ROUTE_COLORS } from './routeColors';
