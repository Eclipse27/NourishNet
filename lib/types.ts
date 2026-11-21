/**
 * NourishNet Phase E: TypeScript Definitions & Data Contracts
 * Mirroring Phase A, B, C, and D Python contracts.
 */

export type UserRole = 'ADMIN' | 'DONOR' | 'NGO' | 'DRIVER';

export interface UserSession {
  userId: string;
  name: string;
  role: UserRole;
  title: string;
  associatedNodeId?: string;
  email: string;
}

export type FoodCategory = 'Cooked_Meals' | 'Fresh_Produce' | 'Packaged_Food' | 'Bakery_Pastry';
export type DietaryType = 'Any' | 'Vegetarian' | 'Non_Vegetarian';
export type StorageType = 'Insulated Container' | 'Refrigerated Cold Chain' | 'Ambient Storage';

export interface ChennaiNode {
  node_id: string;
  name: string;
  node_type: 'depot' | 'donor' | 'recipient';
  lat: number;
  lon: number;
  capacity_kg: number;
  priority_weight: number;
  zone: string;
}

export interface DonorItem {
  donor_id: string;
  name: string;
  lat: number;
  lon: number;
  food_category: FoodCategory;
  dietary_type: DietaryType;
  quantity_kg: number;
  preparation_time_hours_ago: number;
  ambient_temp_c: number;
  storage_type: StorageType;
  reported_shelf_life_hours: number;
  requires_cold_chain: boolean;
  status: 'Available' | 'Assigned' | 'Picked_Up' | 'Delivered';
  createdAt?: string;
}

export interface NGOItem {
  ngo_id: string;
  name: string;
  lat: number;
  lon: number;
  daily_demand_kg: number;
  storage_capacity_kg: number;
  current_inventory_kg: number;
  vulnerability_weight: number;
  accepted_categories: string[];
  accepted_dietary: string[];
  is_verified: boolean;
  is_active: boolean;
  zone: string;
}

export interface VehicleItem {
  vehicle_id: string;
  name: string;
  capacity_kg: number;
  max_shift_hours: number;
  speed_kmh: number;
  driver_name: string;
  current_load_kg: number;
  status: 'IDLE' | 'ACTIVE_DISPATCH' | 'MAINTENANCE';
}

export interface RouteStop {
  stop_index: number;
  stop_type: 'DEPOT_START' | 'PICKUP' | 'DELIVERY' | 'DEPOT_END';
  node_id: string;
  node_name: string;
  lat: number;
  lon: number;
  shipment_id?: string;
  mass_kg: number;
  cumulative_load_kg: number;
  arrival_time_min: number;
  departure_time_min: number;
  remaining_shelf_life_min?: number;
  is_safe?: boolean;
}

export interface VehicleRoutePlan {
  vehicle_id: string;
  vehicle_name: string;
  total_distance_km: number;
  total_duration_min: number;
  total_load_kg: number;
  capacity_utilization_pct: number;
  shift_utilization_pct: number;
  stops: RouteStop[];
  is_shift_compliant: boolean;
}

export interface AllocationRecordView {
  allocation_id: string;
  donor_id: string;
  donor_name: string;
  ngo_id: string;
  ngo_name: string;
  food_category: string;
  allocated_kg: number;
  perishability_margin_hours: number;
  status: 'PENDING_DISPATCH' | 'IN_TRANSIT' | 'DELIVERED_SAFE';
}

export interface AllocationRejectionView {
  donor_id: string;
  ngo_id?: string;
  quantity_kg: number;
  reason: string;
  explanation: string;
}

export interface PipelineScenarioSummary {
  scenario_id: string;
  scenario_number: number;
  name: string;
  description: string;
  total_supply_kg: number;
  total_demand_kg: number;
  allocated_kg: number;
  safe_delivered_kg: number;
  expired_kg: number;
  unserved_kg: number;
  allocation_efficiency_pct: number;
  jains_fairness_index: number;
  gini_coefficient: number;
  hhi: number;
  total_distance_km: number;
  total_duration_min: number;
  active_vehicles: number;
  max_tour_hours: number;
  perishability_violations: number;
  shift_violations: number;
  routes: VehicleRoutePlan[];
  allocations: AllocationRecordView[];
  rejections: AllocationRejectionView[];
}

export interface SystemIncident {
  id: string;
  timestamp: string;
  severity: 'CRITICAL' | 'WARNING' | 'INFO';
  category: 'PERISHABILITY' | 'SHIFT_LIMIT' | 'ROAD_DISRUPTION' | 'STORAGE_CAPACITY';
  title: string;
  description: string;
  nodeId?: string;
  vehicleId?: string;
  resolved: boolean;
}

export interface QRCustodyEvent {
  eventId: string;
  timestamp: string;
  action: 'INTAKE_REGISTERED' | 'PICKUP_VERIFIED' | 'TRANSIT_CHECKPOINT' | 'HANDOVER_COMPLETED';
  actorName: string;
  actorRole: string;
  location: string;
  notes: string;
  hashSignature: string;
}

export interface QRShipmentManifest {
  shipmentId: string;
  donorId: string;
  donorName: string;
  ngoId: string;
  ngoName: string;
  category: string;
  massKg: number;
  prepTime: string;
  safeExpiry: string;
  currentStatus: 'PENDING' | 'IN_TRANSIT' | 'DELIVERED';
  timeline: QRCustodyEvent[];
}

