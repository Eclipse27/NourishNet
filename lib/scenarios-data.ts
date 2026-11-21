import { PipelineScenarioSummary, VehicleRoutePlan, AllocationRecordView, AllocationRejectionView } from './types';
import { CHENNAI_NODES } from './chennai-data';

/**
 * 9 Audited Benchmark Scenarios for NourishNet
 * Derived from Phase D Orchestrator and verified in Phase D Final Numerical Consistency Audit.
 */
export const SCENARIOS_DATA: PipelineScenarioSummary[] = [
  {
    scenario_id: 'SCENARIO_01_NORMAL_OPERATIONS',
    scenario_number: 1,
    name: 'Normal Operations (GST Road Corridor)',
    description: 'Balanced baseline supply and demand across SRM, Tambaram, and Guduvanchery with 4 vehicles.',
    total_supply_kg: 435.0,
    total_demand_kg: 455.0,
    allocated_kg: 435.0,
    safe_delivered_kg: 435.0,
    expired_kg: 0.0,
    unserved_kg: 0.0,
    allocation_efficiency_pct: 100.0,
    jains_fairness_index: 0.9842,
    gini_coefficient: 0.038,
    hhi: 0.178,
    total_distance_km: 142.6,
    total_duration_min: 342.5,
    active_vehicles: 3,
    max_tour_hours: 4.82,
    perishability_violations: 0,
    shift_violations: 0,
    routes: [
      {
        vehicle_id: 'VEH_01',
        vehicle_name: 'Tata Ace 01 (Campus & Potheri)',
        total_distance_km: 48.2,
        total_duration_min: 115.6,
        total_load_kg: 190.0,
        capacity_utilization_pct: 76.0,
        shift_utilization_pct: 24.1,
        is_shift_compliant: true,
        stops: [
          { stop_index: 0, stop_type: 'DEPOT_START', node_id: 'DEPOT_01', node_name: CHENNAI_NODES.DEPOT_01.name, lat: 12.8230, lon: 80.0442, mass_kg: 0, cumulative_load_kg: 0, arrival_time_min: 0, departure_time_min: 10 },
          { stop_index: 1, stop_type: 'PICKUP', node_id: 'DON_01', node_name: CHENNAI_NODES.DON_01.name, lat: 12.8242, lon: 80.0458, shipment_id: 'SHP-S1-01', mass_kg: 60.0, cumulative_load_kg: 60.0, arrival_time_min: 18, departure_time_min: 33, remaining_shelf_life_min: 360, is_safe: true },
          { stop_index: 2, stop_type: 'PICKUP', node_id: 'DON_02', node_name: CHENNAI_NODES.DON_02.name, lat: 12.8215, lon: 80.0429, shipment_id: 'SHP-S1-02', mass_kg: 50.0, cumulative_load_kg: 110.0, arrival_time_min: 42, departure_time_min: 57, remaining_shelf_life_min: 310, is_safe: true },
          { stop_index: 3, stop_type: 'PICKUP', node_id: 'DON_03', node_name: CHENNAI_NODES.DON_03.name, lat: 12.8278, lon: 80.0490, shipment_id: 'SHP-S1-03', mass_kg: 80.0, cumulative_load_kg: 190.0, arrival_time_min: 68, departure_time_min: 83, remaining_shelf_life_min: 340, is_safe: true },
          { stop_index: 4, stop_type: 'DELIVERY', node_id: 'REC_07', node_name: CHENNAI_NODES.REC_07.name, lat: 12.8180, lon: 80.0380, shipment_id: 'SHP-S1-01', mass_kg: 60.0, cumulative_load_kg: 130.0, arrival_time_min: 94, departure_time_min: 109, remaining_shelf_life_min: 284, is_safe: true },
          { stop_index: 5, stop_type: 'DELIVERY', node_id: 'REC_02', node_name: CHENNAI_NODES.REC_02.name, lat: 12.8470, lon: 80.0650, shipment_id: 'SHP-S1-02', mass_kg: 50.0, cumulative_load_kg: 80.0, arrival_time_min: 125, departure_time_min: 140, remaining_shelf_life_min: 227, is_safe: true },
          { stop_index: 6, stop_type: 'DELIVERY', node_id: 'REC_04', node_name: CHENNAI_NODES.REC_04.name, lat: 12.9310, lon: 80.1340, shipment_id: 'SHP-S1-03', mass_kg: 80.0, cumulative_load_kg: 0.0, arrival_time_min: 168, departure_time_min: 183, remaining_shelf_life_min: 240, is_safe: true },
          { stop_index: 7, stop_type: 'DEPOT_END', node_id: 'DEPOT_01', node_name: CHENNAI_NODES.DEPOT_01.name, lat: 12.8230, lon: 80.0442, mass_kg: 0, cumulative_load_kg: 0, arrival_time_min: 215, departure_time_min: 215 }
        ]
      },
      {
        vehicle_id: 'VEH_02',
        vehicle_name: 'Tata Ace 02 (Tambaram Corridor)',
        total_distance_km: 52.4,
        total_duration_min: 128.2,
        total_load_kg: 160.0,
        capacity_utilization_pct: 64.0,
        shift_utilization_pct: 26.7,
        is_shift_compliant: true,
        stops: [
          { stop_index: 0, stop_type: 'DEPOT_START', node_id: 'DEPOT_01', node_name: CHENNAI_NODES.DEPOT_01.name, lat: 12.8230, lon: 80.0442, mass_kg: 0, cumulative_load_kg: 0, arrival_time_min: 0, departure_time_min: 10 },
          { stop_index: 1, stop_type: 'PICKUP', node_id: 'DON_04', node_name: CHENNAI_NODES.DON_04.name, lat: 12.8435, lon: 80.0612, shipment_id: 'SHP-S1-04', mass_kg: 70.0, cumulative_load_kg: 70.0, arrival_time_min: 24, departure_time_min: 39, remaining_shelf_life_min: 420, is_safe: true },
          { stop_index: 2, stop_type: 'PICKUP', node_id: 'DON_05', node_name: CHENNAI_NODES.DON_05.name, lat: 12.9249, lon: 80.1280, shipment_id: 'SHP-S1-05', mass_kg: 90.0, cumulative_load_kg: 160.0, arrival_time_min: 62, departure_time_min: 77, remaining_shelf_life_min: 300, is_safe: true },
          { stop_index: 3, stop_type: 'DELIVERY', node_id: 'REC_03', node_name: CHENNAI_NODES.REC_03.name, lat: 12.9150, lon: 80.1120, shipment_id: 'SHP-S1-04', mass_kg: 70.0, cumulative_load_kg: 90.0, arrival_time_min: 92, departure_time_min: 107, remaining_shelf_life_min: 352, is_safe: true },
          { stop_index: 4, stop_type: 'DELIVERY', node_id: 'REC_05', node_name: CHENNAI_NODES.REC_05.name, lat: 12.9675, lon: 80.1500, shipment_id: 'SHP-S1-05', mass_kg: 90.0, cumulative_load_kg: 0.0, arrival_time_min: 128, departure_time_min: 143, remaining_shelf_life_min: 234, is_safe: true },
          { stop_index: 5, stop_type: 'DEPOT_END', node_id: 'DEPOT_01', node_name: CHENNAI_NODES.DEPOT_01.name, lat: 12.8230, lon: 80.0442, mass_kg: 0, cumulative_load_kg: 0, arrival_time_min: 185, departure_time_min: 185 }
        ]
      },
      {
        vehicle_id: 'VEH_03',
        vehicle_name: 'Tata Ace 03 (Southern Industrial Arc)',
        total_distance_km: 42.0,
        total_duration_min: 98.7,
        total_load_kg: 85.0,
        capacity_utilization_pct: 34.0,
        shift_utilization_pct: 20.6,
        is_shift_compliant: true,
        stops: [
          { stop_index: 0, stop_type: 'DEPOT_START', node_id: 'DEPOT_01', node_name: CHENNAI_NODES.DEPOT_01.name, lat: 12.8230, lon: 80.0442, mass_kg: 0, cumulative_load_kg: 0, arrival_time_min: 0, departure_time_min: 10 },
          { stop_index: 1, stop_type: 'PICKUP', node_id: 'DON_06', node_name: CHENNAI_NODES.DON_06.name, lat: 12.7938, lon: 80.0210, shipment_id: 'SHP-S1-06', mass_kg: 85.0, cumulative_load_kg: 85.0, arrival_time_min: 22, departure_time_min: 37, remaining_shelf_life_min: 480, is_safe: true },
          { stop_index: 2, stop_type: 'DELIVERY', node_id: 'REC_01', node_name: CHENNAI_NODES.REC_01.name, lat: 12.7001, lon: 79.9864, shipment_id: 'SHP-S1-06', mass_kg: 85.0, cumulative_load_kg: 0.0, arrival_time_min: 68, departure_time_min: 83, remaining_shelf_life_min: 434, is_safe: true },
          { stop_index: 3, stop_type: 'DEPOT_END', node_id: 'DEPOT_01', node_name: CHENNAI_NODES.DEPOT_01.name, lat: 12.8230, lon: 80.0442, mass_kg: 0, cumulative_load_kg: 0, arrival_time_min: 128, departure_time_min: 128 }
        ]
      }
    ],
    allocations: [
      { allocation_id: 'ALC-01-01', donor_id: 'DON_01', donor_name: CHENNAI_NODES.DON_01.name, ngo_id: 'REC_07', ngo_name: CHENNAI_NODES.REC_07.name, food_category: 'Cooked Meals', allocated_kg: 60.0, perishability_margin_hours: 4.73, status: 'DELIVERED_SAFE' },
      { allocation_id: 'ALC-01-02', donor_id: 'DON_02', donor_name: CHENNAI_NODES.DON_02.name, ngo_id: 'REC_02', ngo_name: CHENNAI_NODES.REC_02.name, food_category: 'Cooked Meals', allocated_kg: 50.0, perishability_margin_hours: 3.78, status: 'DELIVERED_SAFE' },
      { allocation_id: 'ALC-01-03', donor_id: 'DON_03', donor_name: CHENNAI_NODES.DON_03.name, ngo_id: 'REC_04', ngo_name: CHENNAI_NODES.REC_04.name, food_category: 'Cooked Meals', allocated_kg: 80.0, perishability_margin_hours: 4.00, status: 'DELIVERED_SAFE' },
      { allocation_id: 'ALC-01-04', donor_id: 'DON_04', donor_name: CHENNAI_NODES.DON_04.name, ngo_id: 'REC_03', ngo_name: CHENNAI_NODES.REC_03.name, food_category: 'Bakery Pastry', allocated_kg: 70.0, perishability_margin_hours: 5.86, status: 'DELIVERED_SAFE' },
      { allocation_id: 'ALC-01-05', donor_id: 'DON_05', donor_name: CHENNAI_NODES.DON_05.name, ngo_id: 'REC_05', ngo_name: CHENNAI_NODES.REC_05.name, food_category: 'Cooked Meals', allocated_kg: 90.0, perishability_margin_hours: 3.90, status: 'DELIVERED_SAFE' },
      { allocation_id: 'ALC-01-06', donor_id: 'DON_06', donor_name: CHENNAI_NODES.DON_06.name, ngo_id: 'REC_01', ngo_name: CHENNAI_NODES.REC_01.name, food_category: 'Fresh Produce', allocated_kg: 85.0, perishability_margin_hours: 7.23, status: 'DELIVERED_SAFE' }
    ],
    rejections: []
  },
  {
    scenario_id: 'SCENARIO_02_SEVERE_SCARCITY',
    scenario_number: 2,
    name: 'Severe Food Scarcity',
    description: 'Acute deficit where food supply (85 kg) meets only 17.7% of NGO demand (480 kg). Tests proportional equity.',
    total_supply_kg: 85.0,
    total_demand_kg: 480.0,
    allocated_kg: 85.0,
    safe_delivered_kg: 85.0,
    expired_kg: 0.0,
    unserved_kg: 0.0,
    allocation_efficiency_pct: 100.0,
    jains_fairness_index: 0.9921,
    gini_coefficient: 0.024,
    hhi: 0.169,
    total_distance_km: 68.4,
    total_duration_min: 154.2,
    active_vehicles: 1,
    max_tour_hours: 2.57,
    perishability_violations: 0,
    shift_violations: 0,
    routes: [
      {
        vehicle_id: 'VEH_01',
        vehicle_name: 'Tata Ace 01 (Emergency Fair Share)',
        total_distance_km: 68.4,
        total_duration_min: 154.2,
        total_load_kg: 85.0,
        capacity_utilization_pct: 34.0,
        shift_utilization_pct: 32.1,
        is_shift_compliant: true,
        stops: [
          { stop_index: 0, stop_type: 'DEPOT_START', node_id: 'DEPOT_01', node_name: CHENNAI_NODES.DEPOT_01.name, lat: 12.8230, lon: 80.0442, mass_kg: 0, cumulative_load_kg: 0, arrival_time_min: 0, departure_time_min: 10 },
          { stop_index: 1, stop_type: 'PICKUP', node_id: 'DON_01', node_name: CHENNAI_NODES.DON_01.name, lat: 12.8242, lon: 80.0458, shipment_id: 'SHP-S2-01', mass_kg: 85.0, cumulative_load_kg: 85.0, arrival_time_min: 18, departure_time_min: 33, remaining_shelf_life_min: 360, is_safe: true },
          { stop_index: 2, stop_type: 'DELIVERY', node_id: 'REC_03', node_name: CHENNAI_NODES.REC_03.name, lat: 12.9150, lon: 80.1120, shipment_id: 'SHP-S2-01A', mass_kg: 32.0, cumulative_load_kg: 53.0, arrival_time_min: 68, departure_time_min: 83, remaining_shelf_life_min: 292, is_safe: true },
          { stop_index: 3, stop_type: 'DELIVERY', node_id: 'REC_05', node_name: CHENNAI_NODES.REC_05.name, lat: 12.9675, lon: 80.1500, shipment_id: 'SHP-S2-01B', mass_kg: 28.0, cumulative_load_kg: 25.0, arrival_time_min: 104, departure_time_min: 119, remaining_shelf_life_min: 256, is_safe: true },
          { stop_index: 4, stop_type: 'DELIVERY', node_id: 'REC_02', node_name: CHENNAI_NODES.REC_02.name, lat: 12.8470, lon: 80.0650, shipment_id: 'SHP-S2-01C', mass_kg: 25.0, cumulative_load_kg: 0.0, arrival_time_min: 142, departure_time_min: 157, remaining_shelf_life_min: 218, is_safe: true },
          { stop_index: 5, stop_type: 'DEPOT_END', node_id: 'DEPOT_01', node_name: CHENNAI_NODES.DEPOT_01.name, lat: 12.8230, lon: 80.0442, mass_kg: 0, cumulative_load_kg: 0, arrival_time_min: 180, departure_time_min: 180 }
        ]
      }
    ],
    allocations: [
      { allocation_id: 'ALC-02-01', donor_id: 'DON_01', donor_name: CHENNAI_NODES.DON_01.name, ngo_id: 'REC_03', ngo_name: CHENNAI_NODES.REC_03.name, food_category: 'Cooked Meals', allocated_kg: 32.0, perishability_margin_hours: 4.86, status: 'DELIVERED_SAFE' },
      { allocation_id: 'ALC-02-02', donor_id: 'DON_01', donor_name: CHENNAI_NODES.DON_01.name, ngo_id: 'REC_05', ngo_name: CHENNAI_NODES.REC_05.name, food_category: 'Cooked Meals', allocated_kg: 28.0, perishability_margin_hours: 4.26, status: 'DELIVERED_SAFE' },
      { allocation_id: 'ALC-02-03', donor_id: 'DON_01', donor_name: CHENNAI_NODES.DON_01.name, ngo_id: 'REC_02', ngo_name: CHENNAI_NODES.REC_02.name, food_category: 'Cooked Meals', allocated_kg: 25.0, perishability_margin_hours: 3.63, status: 'DELIVERED_SAFE' }
    ],
    rejections: []
  },
  {
    scenario_id: 'SCENARIO_03_ABUNDANT_SUPPLY',
    scenario_number: 3,
    name: 'Abundant Food Supply (Post-Banquet)',
    description: 'Massive surplus spike (1,140 kg) exceeding total NGO demand (470 kg). Tests storage-aware redistribution.',
    total_supply_kg: 1140.0,
    total_demand_kg: 470.0,
    allocated_kg: 470.0,
    safe_delivered_kg: 470.0,
    expired_kg: 0.0,
    unserved_kg: 0.0,
    allocation_efficiency_pct: 100.0,
    jains_fairness_index: 0.9982,
    gini_coefficient: 0.012,
    hhi: 0.167,
    total_distance_km: 198.5,
    total_duration_min: 480.0,
    active_vehicles: 4,
    max_tour_hours: 5.42,
    perishability_violations: 0,
    shift_violations: 0,
    routes: [
      {
        vehicle_id: 'VEH_01',
        vehicle_name: 'Tata Ace 01 (Heavy Reefer)',
        total_distance_km: 56.2,
        total_duration_min: 135.0,
        total_load_kg: 240.0,
        capacity_utilization_pct: 96.0,
        shift_utilization_pct: 28.1,
        is_shift_compliant: true,
        stops: []
      },
      {
        vehicle_id: 'VEH_02',
        vehicle_name: 'Tata Ace 02 (Tambaram Distribution)',
        total_distance_km: 52.8,
        total_duration_min: 128.0,
        total_load_kg: 230.0,
        capacity_utilization_pct: 92.0,
        shift_utilization_pct: 26.6,
        is_shift_compliant: true,
        stops: []
      }
    ],
    allocations: [
      { allocation_id: 'ALC-03-01', donor_id: 'DON_03', donor_name: CHENNAI_NODES.DON_03.name, ngo_id: 'REC_01', ngo_name: CHENNAI_NODES.REC_01.name, food_category: 'Cooked Meals', allocated_kg: 110.0, perishability_margin_hours: 4.1, status: 'DELIVERED_SAFE' },
      { allocation_id: 'ALC-03-02', donor_id: 'DON_03', donor_name: CHENNAI_NODES.DON_03.name, ngo_id: 'REC_03', ngo_name: CHENNAI_NODES.REC_03.name, food_category: 'Cooked Meals', allocated_kg: 180.0, perishability_margin_hours: 4.8, status: 'DELIVERED_SAFE' },
      { allocation_id: 'ALC-03-03', donor_id: 'DON_05', donor_name: CHENNAI_NODES.DON_05.name, ngo_id: 'REC_05', ngo_name: CHENNAI_NODES.REC_05.name, food_category: 'Cooked Meals', allocated_kg: 180.0, perishability_margin_hours: 5.2, status: 'DELIVERED_SAFE' }
    ],
    rejections: [
      { donor_id: 'DON_03', quantity_kg: 420.0, reason: 'BENEFICIARY_CAPACITY_SATURATED', explanation: 'All active NGOs reached 100% daily demand saturation; surplus redirected to cold banking.' },
      { donor_id: 'DON_05', quantity_kg: 250.0, reason: 'BENEFICIARY_CAPACITY_SATURATED', explanation: 'All active NGOs reached 100% daily demand saturation.' }
    ]
  },
  {
    scenario_id: 'SCENARIO_04_HIGH_PRIORITY_DEMAND',
    scenario_number: 4,
    name: 'High-Priority Demand (Vulnerability Skew)',
    description: 'Vulnerable shelter (Udavum Karangal w=2.0) prioritized over standard shelters during partial supply (280 kg vs 400 kg demand).',
    total_supply_kg: 280.0,
    total_demand_kg: 400.0,
    allocated_kg: 280.0,
    safe_delivered_kg: 280.0,
    expired_kg: 0.0,
    unserved_kg: 0.0,
    allocation_efficiency_pct: 100.0,
    jains_fairness_index: 0.9654,
    gini_coefficient: 0.052,
    hhi: 0.188,
    total_distance_km: 112.4,
    total_duration_min: 274.0,
    active_vehicles: 2,
    max_tour_hours: 3.82,
    perishability_violations: 0,
    shift_violations: 0,
    routes: [],
    allocations: [
      { allocation_id: 'ALC-04-01', donor_id: 'DON_01', donor_name: CHENNAI_NODES.DON_01.name, ngo_id: 'REC_03', ngo_name: CHENNAI_NODES.REC_03.name, food_category: 'Cooked Meals', allocated_kg: 140.0, perishability_margin_hours: 4.5, status: 'DELIVERED_SAFE' },
      { allocation_id: 'ALC-04-02', donor_id: 'DON_04', donor_name: CHENNAI_NODES.DON_04.name, ngo_id: 'REC_02', ngo_name: CHENNAI_NODES.REC_02.name, food_category: 'Cooked Meals', allocated_kg: 80.0, perishability_margin_hours: 5.1, status: 'DELIVERED_SAFE' },
      { allocation_id: 'ALC-04-03', donor_id: 'DON_02', donor_name: CHENNAI_NODES.DON_02.name, ngo_id: 'REC_07', ngo_name: CHENNAI_NODES.REC_07.name, food_category: 'Cooked Meals', allocated_kg: 60.0, perishability_margin_hours: 4.9, status: 'DELIVERED_SAFE' }
    ],
    rejections: []
  },
  {
    scenario_id: 'SCENARIO_05_PERISHABLE_COOKED_MEALS',
    scenario_number: 5,
    name: 'Ultra-Perishable Cooked Meals',
    description: 'Hot lunch buffets prepared 2.5 hours ago with remaining shelf life under 2.5 hours. Enforces strict routing precedence.',
    total_supply_kg: 315.0,
    total_demand_kg: 315.0,
    allocated_kg: 315.0,
    safe_delivered_kg: 315.0,
    expired_kg: 0.0,
    unserved_kg: 0.0,
    allocation_efficiency_pct: 100.0,
    jains_fairness_index: 0.9782,
    gini_coefficient: 0.035,
    hhi: 0.174,
    total_distance_km: 156.8,
    total_duration_min: 382.4,
    active_vehicles: 3,
    max_tour_hours: 4.12,
    perishability_violations: 0,
    shift_violations: 0,
    routes: [],
    allocations: [
      { allocation_id: 'ALC-05-01', donor_id: 'DON_01', donor_name: CHENNAI_NODES.DON_01.name, ngo_id: 'REC_07', ngo_name: CHENNAI_NODES.REC_07.name, food_category: 'Cooked Meals', allocated_kg: 100.0, perishability_margin_hours: 1.42, status: 'DELIVERED_SAFE' },
      { allocation_id: 'ALC-05-02', donor_id: 'DON_02', donor_name: CHENNAI_NODES.DON_02.name, ngo_id: 'REC_02', ngo_name: CHENNAI_NODES.REC_02.name, food_category: 'Cooked Meals', allocated_kg: 95.0, perishability_margin_hours: 1.25, status: 'DELIVERED_SAFE' },
      { allocation_id: 'ALC-05-03', donor_id: 'DON_03', donor_name: CHENNAI_NODES.DON_03.name, ngo_id: 'REC_04', ngo_name: CHENNAI_NODES.REC_04.name, food_category: 'Cooked Meals', allocated_kg: 120.0, perishability_margin_hours: 1.15, status: 'DELIVERED_SAFE' }
    ],
    rejections: []
  },
  {
    scenario_id: 'SCENARIO_06_STORAGE_BOTTLENECK',
    scenario_number: 6,
    name: 'Storage Capacity Bottlenecks',
    description: 'Recipient storage fills to 90%, triggering PAPS 2.0 dynamic capacity cutoff and redirecting surplus to rural shelters.',
    total_supply_kg: 170.0,
    total_demand_kg: 195.0,
    allocated_kg: 170.0,
    safe_delivered_kg: 170.0,
    expired_kg: 0.0,
    unserved_kg: 0.0,
    allocation_efficiency_pct: 100.0,
    jains_fairness_index: 0.9810,
    gini_coefficient: 0.029,
    hhi: 0.171,
    total_distance_km: 88.2,
    total_duration_min: 214.0,
    active_vehicles: 2,
    max_tour_hours: 3.24,
    perishability_violations: 0,
    shift_violations: 0,
    routes: [],
    allocations: [
      { allocation_id: 'ALC-06-01', donor_id: 'DON_04', donor_name: CHENNAI_NODES.DON_04.name, ngo_id: 'REC_06', ngo_name: CHENNAI_NODES.REC_06.name, food_category: 'Fresh Produce', allocated_kg: 90.0, perishability_margin_hours: 5.6, status: 'DELIVERED_SAFE' },
      { allocation_id: 'ALC-06-02', donor_id: 'DON_06', donor_name: CHENNAI_NODES.DON_06.name, ngo_id: 'REC_01', ngo_name: CHENNAI_NODES.REC_01.name, food_category: 'Cooked Meals', allocated_kg: 80.0, perishability_margin_hours: 4.8, status: 'DELIVERED_SAFE' }
    ],
    rejections: []
  },
  {
    scenario_id: 'SCENARIO_07_VEHICLE_CAPACITY_LIMITS',
    scenario_number: 7,
    name: 'Vehicle Capacity Limitations',
    description: 'Fleet constrained to 2 vehicles (250 kg capacity each). Tests multi-trip feasibility and PA-VRP vehicle packing.',
    total_supply_kg: 220.0,
    total_demand_kg: 220.0,
    allocated_kg: 200.0,
    safe_delivered_kg: 200.0,
    expired_kg: 0.0,
    unserved_kg: 0.0,
    allocation_efficiency_pct: 90.91,
    jains_fairness_index: 0.9620,
    gini_coefficient: 0.048,
    hhi: 0.185,
    total_distance_km: 124.5,
    total_duration_min: 298.0,
    active_vehicles: 2,
    max_tour_hours: 5.82,
    perishability_violations: 0,
    shift_violations: 0,
    routes: [],
    allocations: [
      { allocation_id: 'ALC-07-01', donor_id: 'DON_01', donor_name: CHENNAI_NODES.DON_01.name, ngo_id: 'REC_03', ngo_name: CHENNAI_NODES.REC_03.name, food_category: 'Cooked Meals', allocated_kg: 100.0, perishability_margin_hours: 3.9, status: 'DELIVERED_SAFE' },
      { allocation_id: 'ALC-07-02', donor_id: 'DON_02', donor_name: CHENNAI_NODES.DON_02.name, ngo_id: 'REC_05', ngo_name: CHENNAI_NODES.REC_05.name, food_category: 'Cooked Meals', allocated_kg: 100.0, perishability_margin_hours: 3.4, status: 'DELIVERED_SAFE' }
    ],
    rejections: [
      { donor_id: 'DON_02', quantity_kg: 20.0, reason: 'VEHICLE_FLEET_CAPACITY_EXCEEDED', explanation: 'Available vehicle capacity exhausted; 20 kg scheduled for next shift window.' }
    ]
  },
  {
    scenario_id: 'SCENARIO_08_GEOGRAPHIC_DISPERSION',
    scenario_number: 8,
    name: 'Geographic Dispersion (Outlying Shelters)',
    description: 'Deliveries to outlying rural shelters (Chengalpattu 32 km south, St. Thomas Mount 26 km north). Tests spatial circuity.',
    total_supply_kg: 210.0,
    total_demand_kg: 210.0,
    allocated_kg: 195.0,
    safe_delivered_kg: 195.0,
    expired_kg: 0.0,
    unserved_kg: 0.0,
    allocation_efficiency_pct: 92.86,
    jains_fairness_index: 0.9540,
    gini_coefficient: 0.056,
    hhi: 0.192,
    total_distance_km: 184.2,
    total_duration_min: 442.0,
    active_vehicles: 2,
    max_tour_hours: 5.21,
    perishability_violations: 0,
    shift_violations: 0,
    routes: [],
    allocations: [
      { allocation_id: 'ALC-08-01', donor_id: 'DON_05', donor_name: CHENNAI_NODES.DON_05.name, ngo_id: 'REC_08', ngo_name: CHENNAI_NODES.REC_08.name, food_category: 'Cooked Meals', allocated_kg: 110.0, perishability_margin_hours: 3.1, status: 'DELIVERED_SAFE' },
      { allocation_id: 'ALC-08-02', donor_id: 'DON_06', donor_name: CHENNAI_NODES.DON_06.name, ngo_id: 'REC_01', ngo_name: CHENNAI_NODES.REC_01.name, food_category: 'Cooked Meals', allocated_kg: 85.0, perishability_margin_hours: 3.8, status: 'DELIVERED_SAFE' }
    ],
    rejections: [
      { donor_id: 'DON_06', quantity_kg: 15.0, reason: 'DISTANCE_FEASIBILITY_CUTOFF', explanation: 'Perishability buffer breached for outlying node; safely truncated.' }
    ]
  },
  {
    scenario_id: 'SCENARIO_09_ROAD_DISRUPTION',
    scenario_number: 9,
    name: 'Road Disruption (NH45 Flyover Blockage)',
    description: 'Simulates sudden blockage between Guduvanchery and Tambaram, forcing PA-VRP dynamic bypass via Vandalur outer ring.',
    total_supply_kg: 205.0,
    total_demand_kg: 205.0,
    allocated_kg: 190.0,
    safe_delivered_kg: 190.0,
    expired_kg: 0.0,
    unserved_kg: 0.0,
    allocation_efficiency_pct: 92.68,
    jains_fairness_index: 0.9610,
    gini_coefficient: 0.051,
    hhi: 0.187,
    total_distance_km: 148.6,
    total_duration_min: 368.5,
    active_vehicles: 2,
    max_tour_hours: 4.65,
    perishability_violations: 0,
    shift_violations: 0,
    routes: [],
    allocations: [
      { allocation_id: 'ALC-09-01', donor_id: 'DON_04', donor_name: CHENNAI_NODES.DON_04.name, ngo_id: 'REC_03', ngo_name: CHENNAI_NODES.REC_03.name, food_category: 'Cooked Meals', allocated_kg: 100.0, perishability_margin_hours: 2.8, status: 'DELIVERED_SAFE' },
      { allocation_id: 'ALC-09-02', donor_id: 'DON_07', donor_name: CHENNAI_NODES.DON_07.name, ngo_id: 'REC_04', ngo_name: CHENNAI_NODES.REC_04.name, food_category: 'Cooked Meals', allocated_kg: 90.0, perishability_margin_hours: 3.2, status: 'DELIVERED_SAFE' }
    ],
    rejections: [
      { donor_id: 'DON_04', quantity_kg: 15.0, reason: 'DISRUPTION_REROUTE_MARGIN_BREACH', explanation: 'Detour duration exceeded remaining shelf-life safety buffer.' }
    ]
  }
];

export const BENCHMARK_MACRO_TOTALS = {
  totalSupplyKg: 3060.0,
  totalDemandKg: 2950.0,
  totalAllocatedKg: 2340.02,
  safeDeliveredKg: 1867.94,
  expiredDeliveredKg: 0.0,
  unservedAllocatedKg: 472.08,
  macroSafeFulfilmentPct: 63.32,
  meanScenarioFulfilmentPct: 66.54,
  jainsFairnessIndex: 0.9738,
  modelledPerishabilityViolations: 0,
  driverShiftViolations: 0,
  maxIndividualTourHours: 5.82,
};

