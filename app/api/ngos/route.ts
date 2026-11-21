import { NextResponse } from 'next/server';
import { CHENNAI_NODES } from '@/lib/chennai-data';

export async function GET() {
  const ngos = Object.values(CHENNAI_NODES)
    .filter(n => n.node_type === 'recipient')
    .map(n => ({
      ngo_id: n.node_id,
      name: n.name,
      lat: n.lat,
      lon: n.lon,
      daily_demand_kg: Math.round(n.capacity_kg * 0.6),
      storage_capacity_kg: n.capacity_kg,
      vulnerability_weight: n.priority_weight,
      zone: n.zone,
      is_verified: true,
      is_active: true,
    }));

  return NextResponse.json({ ngos });
}

