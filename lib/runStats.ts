import type { RunResult } from './types';

export function ngoStats(run: RunResult) {
  return run.ngos.map((n) => {
    const allocated = run.allocations.filter((a) => a.ngo_id === n.ngo_id).reduce((s, a) => s + a.allocated_kg, 0);
    const ships = run.shipments.filter((s) => s.ngo_id === n.ngo_id);
    const delivered = ships.filter((s) => s.status === 'SAFE').reduce((s, x) => s + x.quantity_kg, 0);
    const held = ships.filter((s) => s.status === 'HELD_BACK').reduce((s, x) => s + x.quantity_kg, 0);
    return { ...n, allocated, delivered, held, heldCount: ships.filter((s) => s.status === 'HELD_BACK').length, ships };
  });
}

export function lotStats(run: RunResult) {
  return run.lots.map((l) => {
    const ships = run.shipments.filter((s) => s.donor_id === l.donor_id);
    const delivered = ships.filter((s) => s.status === 'SAFE').reduce((s, x) => s + x.quantity_kg, 0);
    const held = ships.filter((s) => s.status === 'HELD_BACK').reduce((s, x) => s + x.quantity_kg, 0);
    return { ...l, ships, delivered, held, unallocated: l.quantity_kg - ships.reduce((s, x) => s + x.quantity_kg, 0) };
  });
}

export const INVARIANT_LABELS: Record<string, string> = {
  mass_conservation: 'Mass conservation',
  eligibility_and_compatibility: 'Eligibility and compatibility',
  ngo_storage_capacity: 'NGO storage capacity',
  pickup_before_delivery_precedence: 'Pickup before drop',
  vehicle_capacity_limits: 'Vehicle capacity',
  driver_shift_duration_limits: 'Driver shift (480 min)',
  zero_modelled_perishability_violations: 'Zero shelf-life violations',
};
