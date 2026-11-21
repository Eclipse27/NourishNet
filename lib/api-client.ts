import { PipelineScenarioSummary, DonorItem, NGOItem, SystemIncident, QRShipmentManifest } from './types';
import { SCENARIOS_DATA, BENCHMARK_MACRO_TOTALS } from './scenarios-data';
import { CHENNAI_NODES } from './chennai-data';

/**
 * Typed Frontend Service Layer
 * Interfaces with Next.js API Routes and local pipeline states.
 */
class NourishNetApiClient {
  async getBenchmarkScenarios(): Promise<PipelineScenarioSummary[]> {
    return SCENARIOS_DATA;
  }

  async getScenarioById(scenarioId: string): Promise<PipelineScenarioSummary> {
    const found = SCENARIOS_DATA.find(s => s.scenario_id === scenarioId || s.scenario_number.toString() === scenarioId);
    if (!found) {
      return SCENARIOS_DATA[0];
    }
    return found;
  }

  async getMacroTotals() {
    return BENCHMARK_MACRO_TOTALS;
  }

  async getDonors(): Promise<DonorItem[]> {
    return [
      {
        donor_id: 'DON_01',
        name: CHENNAI_NODES.DON_01.name,
        lat: CHENNAI_NODES.DON_01.lat,
        lon: CHENNAI_NODES.DON_01.lon,
        food_category: 'Cooked_Meals',
        dietary_type: 'Vegetarian',
        quantity_kg: 60.0,
        preparation_time_hours_ago: 1.0,
        ambient_temp_c: 30.0,
        storage_type: 'Insulated Container',
        reported_shelf_life_hours: 4.5,
        requires_cold_chain: false,
        status: 'Available',
        createdAt: '12:30 PM Today'
      },
      {
        donor_id: 'DON_02',
        name: CHENNAI_NODES.DON_02.name,
        lat: CHENNAI_NODES.DON_02.lat,
        lon: CHENNAI_NODES.DON_02.lon,
        food_category: 'Cooked_Meals',
        dietary_type: 'Any',
        quantity_kg: 50.0,
        preparation_time_hours_ago: 1.5,
        ambient_temp_c: 31.0,
        storage_type: 'Insulated Container',
        reported_shelf_life_hours: 4.0,
        requires_cold_chain: false,
        status: 'Assigned',
        createdAt: '11:45 AM Today'
      },
      {
        donor_id: 'DON_03',
        name: CHENNAI_NODES.DON_03.name,
        lat: CHENNAI_NODES.DON_03.lat,
        lon: CHENNAI_NODES.DON_03.lon,
        food_category: 'Cooked_Meals',
        dietary_type: 'Any',
        quantity_kg: 80.0,
        preparation_time_hours_ago: 1.0,
        ambient_temp_c: 30.0,
        storage_type: 'Insulated Container',
        reported_shelf_life_hours: 4.5,
        requires_cold_chain: false,
        status: 'Picked_Up',
        createdAt: '12:15 PM Today'
      },
      {
        donor_id: 'DON_04',
        name: CHENNAI_NODES.DON_04.name,
        lat: CHENNAI_NODES.DON_04.lat,
        lon: CHENNAI_NODES.DON_04.lon,
        food_category: 'Bakery_Pastry',
        dietary_type: 'Vegetarian',
        quantity_kg: 70.0,
        preparation_time_hours_ago: 3.0,
        ambient_temp_c: 29.0,
        storage_type: 'Ambient Storage',
        reported_shelf_life_hours: 12.0,
        requires_cold_chain: false,
        status: 'Available',
        createdAt: '10:00 AM Today'
      },
      {
        donor_id: 'DON_05',
        name: CHENNAI_NODES.DON_05.name,
        lat: CHENNAI_NODES.DON_05.lat,
        lon: CHENNAI_NODES.DON_05.lon,
        food_category: 'Cooked_Meals',
        dietary_type: 'Any',
        quantity_kg: 90.0,
        preparation_time_hours_ago: 2.0,
        ambient_temp_c: 32.0,
        storage_type: 'Insulated Container',
        reported_shelf_life_hours: 4.0,
        requires_cold_chain: false,
        status: 'Assigned',
        createdAt: '11:00 AM Today'
      },
      {
        donor_id: 'DON_06',
        name: CHENNAI_NODES.DON_06.name,
        lat: CHENNAI_NODES.DON_06.lat,
        lon: CHENNAI_NODES.DON_06.lon,
        food_category: 'Fresh_Produce',
        dietary_type: 'Vegetarian',
        quantity_kg: 85.0,
        preparation_time_hours_ago: 4.0,
        ambient_temp_c: 28.0,
        storage_type: 'Ambient Storage',
        reported_shelf_life_hours: 24.0,
        requires_cold_chain: false,
        status: 'Delivered',
        createdAt: '09:30 AM Today'
      }
    ];
  }

  async getNGOs(): Promise<NGOItem[]> {
    return Object.values(CHENNAI_NODES)
      .filter(n => n.node_type === 'recipient')
      .map(n => ({
        ngo_id: n.node_id,
        name: n.name,
        lat: n.lat,
        lon: n.lon,
        daily_demand_kg: n.capacity_kg * 0.6,
        storage_capacity_kg: n.capacity_kg,
        current_inventory_kg: n.capacity_kg * 0.25,
        vulnerability_weight: n.priority_weight,
        accepted_categories: ['Cooked_Meals', 'Fresh_Produce', 'Packaged_Food', 'Bakery_Pastry'],
        accepted_dietary: ['Any', 'Vegetarian', 'Non_Vegetarian'],
        is_verified: true,
        is_active: true,
        zone: n.zone,
      }));
  }

  async getIncidents(): Promise<SystemIncident[]> {
    return [
      {
        id: 'INC-2026-001',
        timestamp: '14:22 UTC',
        severity: 'WARNING',
        category: 'PERISHABILITY',
        title: 'Buffer Margin Compression: DON_03 Batch',
        description: 'Remaining shelf-life buffer compressed to 1.15h at stop REC_04. Route order prioritized to preserve safety buffer.',
        nodeId: 'DON_03',
        vehicleId: 'VEH_01',
        resolved: true,
      },
      {
        id: 'INC-2026-002',
        timestamp: '13:45 UTC',
        severity: 'INFO',
        category: 'ROAD_DISRUPTION',
        title: 'NH45 Flyover Diversion Active',
        description: 'Vandalur outer bypass engaged to circumvent road congestion. Circuity adjusted (+1.8 km).',
        nodeId: 'DON_04',
        vehicleId: 'VEH_02',
        resolved: true,
      },
      {
        id: 'INC-2026-003',
        timestamp: '12:10 UTC',
        severity: 'INFO',
        category: 'STORAGE_CAPACITY',
        title: 'Recipient Capacity Warning: REC_03',
        description: 'Udavum Karangal storage at 85% utilization (187/220 kg). PAPS 2.0 dynamic capacity cap activated.',
        nodeId: 'REC_03',
        resolved: false,
      }
    ];
  }

  async getShipmentManifests(): Promise<QRShipmentManifest[]> {
    return [
      {
        shipmentId: 'SHP-S1-01',
        donorId: 'DON_01',
        donorName: CHENNAI_NODES.DON_01.name,
        ngoId: 'REC_07',
        ngoName: CHENNAI_NODES.REC_07.name,
        category: 'Cooked Meals (Vegetarian Rice & Sambar)',
        massKg: 60.0,
        prepTime: '11:30 AM (2.5h ago)',
        safeExpiry: '04:00 PM (4.5h window)',
        currentStatus: 'DELIVERED',
        timeline: [
          { eventId: 'EVT-01', timestamp: '11:45 AM', action: 'INTAKE_REGISTERED', actorName: 'Ravi Chandran', actorRole: 'Donor Kitchen Lead', location: 'SRM Tech Park', notes: 'Food temperature verified at 68°C', hashSignature: 'sha256:7f8a9e21...04c8' },
          { eventId: 'EVT-02', timestamp: '12:15 PM', action: 'PICKUP_VERIFIED', actorName: 'Muthu Kumar', actorRole: 'Driver / Volunteer', location: 'SRM Tech Park Loading Bay', notes: 'Insulated container sealed with tamper tape', hashSignature: 'sha256:3d21b4a9...89b1' },
          { eventId: 'EVT-03', timestamp: '12:45 PM', action: 'TRANSIT_CHECKPOINT', actorName: 'PA-VRP Telemetry', actorRole: 'Automated GPS', location: 'GST Road Corridor', notes: 'Transit speed 28 km/h nominal', hashSignature: 'sha256:91bc782e...11a2' },
          { eventId: 'EVT-04', timestamp: '01:10 PM', action: 'HANDOVER_COMPLETED', actorName: 'S. Ramanathan', actorRole: 'NGO Receiving Officer', location: 'Kattankulathur Village Relief Society', notes: 'Zero spoilage; temperature maintained at 58°C. Safe delivery logged.', hashSignature: 'sha256:4a7e90c1...ef34' }
        ]
      },
      {
        shipmentId: 'SHP-S1-02',
        donorId: 'DON_02',
        donorName: CHENNAI_NODES.DON_02.name,
        ngoId: 'REC_02',
        ngoName: CHENNAI_NODES.REC_02.name,
        category: 'Cooked Meals (Chapati & Dal)',
        massKg: 50.0,
        prepTime: '12:00 PM (2.0h ago)',
        safeExpiry: '04:30 PM (4.5h window)',
        currentStatus: 'IN_TRANSIT',
        timeline: [
          { eventId: 'EVT-05', timestamp: '12:15 PM', action: 'INTAKE_REGISTERED', actorName: 'Campus Dining Team', actorRole: 'Donor Staff', location: 'SRM Java Green', notes: 'Hot packed in double-wall containers', hashSignature: 'sha256:88fa2b10...32a1' },
          { eventId: 'EVT-06', timestamp: '12:50 PM', action: 'PICKUP_VERIFIED', actorName: 'Muthu Kumar', actorRole: 'Driver / Volunteer', location: 'SRM Java Green', notes: 'Loaded into Tata Ace 01 bay', hashSignature: 'sha256:2910c71a...58b2' }
        ]
      }
    ];
  }
}

export const api = new NourishNetApiClient();

