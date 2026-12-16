// Shapes produced by src/pipeline/serialization.py (API runs and recorded runs alike).

export type Role = 'admin' | 'dispatcher' | 'donor' | 'ngo' | 'driver';

export interface Session {
  mode: 'live' | 'recorded';
  role: Role;
  name: string;
  email?: string;
  donor_id?: string | null;
  ngo_id?: string | null;
  vehicle_id?: string | null;
  mustChangePassword?: boolean;
}

export interface Lot {
  donor_id: string; code: string; label: string; food_category: string; category_label: string;
  quantity_kg: number; quantity_source: string; shelf_life_hours: number; shelf_life_source: string;
  predicted_shelf_life_hours: number | null; prepared_hours_ago: number | null; ambient_temp_c: number | null;
  storage_type: string | null; lat: number | null; lon: number | null;
}
export interface RunNGO {
  ngo_id: string; code: string; label: string; demand_kg: number; demand_source: string;
  storage_capacity_kg: number; vulnerability_weight: number | null; lat: number | null; lon: number | null;
}
export interface Allocation {
  donation_id: string; donor_id: string; donor_code: string; ngo_id: string; ngo_code: string; ngo_label: string;
  food_category: string; allocated_kg: number; shelf_life_hours: number; distance_km: number;
  transit_hours: number; margin_hours: number; weight: number; fairness_debt_credit: number;
  rejection_reason: string; explanation: string;
}
export type ShipmentStatus = 'SAFE' | 'EXPIRED' | 'HELD_BACK';
export interface RunShipment {
  request_id: string; code: string; donor_id: string; donor_code: string; donor_label: string;
  ngo_id: string; ngo_code: string; ngo_label: string; food_category: string; category_label: string;
  quantity_kg: number; shelf_life_hours: number; vehicle_id: string | null; vehicle_code: string | null;
  pickup_min: number | null; delivery_min: number | null; margin_min: number | null;
  spare_after_buffer_min: number | null; status: ShipmentStatus; infeasibility_reason: string;
}
export interface StopAction { action: 'PICKUP' | 'DELIVERY'; request_id: string; shipment_code: string; quantity_kg: number }
export interface Stop {
  seq: number; node_id: string; code: string; label: string; stop_type: string; lat: number; lon: number;
  arrival_min: number; departure_min: number; load_on_departure_kg: number; actions: StopAction[];
}
export interface Route {
  vehicle_id: string; code: string; distance_km: number; duration_min: number; max_load_kg: number;
  capacity_utilization_pct: number; is_feasible: boolean; stops: Stop[];
}
export interface CustodyRecord {
  shipment_code: string; seq: number; event_type: string; actor: string; timestamp: string;
  details: Record<string, unknown>; prev_hash: string; hash: string;
}
export interface RunResult {
  pipeline_id: string; scenario_id: string; scenario_description: string; status: string;
  safety_buffer_min: number; metrics: Record<string, any>; invariants: Record<string, boolean>;
  warnings: string[]; lots: Lot[]; ngos: RunNGO[]; vehicles: { vehicle_id: string; code: string; capacity_kg: number; max_shift_hours: number }[];
  allocations: Allocation[]; rejections: Allocation[]; shipments: RunShipment[]; routes: Route[];
  depot: { node_id: string; lat: number | null; lon: number | null };
  custody?: Record<string, CustodyRecord[]>;
  recorded?: boolean; scenario_number?: number;
}

export interface Site {
  node_id: string; code: string; label: string; type: 'depot' | 'donor' | 'recipient';
  lat: number; lon: number; capacity_kg: number; priority_weight: number; zone: string;
}

/** What the app screens display: either a live API run or a recorded (replayed) one. */
export interface RunView {
  kind: 'live' | 'recorded';
  run: RunResult;
  runId?: number;
  runtimeSeconds?: number;
  createdAt?: string;
  label: string;          // e.g. "RECORDED RUN · S1" or "LIVE RUN #12"
  fallbackReason?: string; // set when live was requested but the API was unreachable
}
