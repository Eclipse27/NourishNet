"""
NourishNet Phase D: 10 Operational Integration Scenarios.

Implements the 10 canonical operational scenarios on the Chennai 17-node geospatial road network:
1. Normal supply and demand.
2. Severe food scarcity.
3. Abundant food supply.
4. High-priority NGO demand.
5. Perishable cooked meals.
6. Storage capacity bottlenecks.
7. Vehicle capacity limitations.
8. Geographic dispersion.
9. Road disruption.
10. Missing or invalid input data.
"""

from typing import Dict, List, Any, Tuple
from src.pipeline.contracts import (
    DonorInput, NGOInput, VehicleInput, OperationalScenario
)
from src.routing.interface import load_node_lookup


def get_scenario(scenario_id: int) -> OperationalScenario:
    """
    Generate one of the 10 mandatory operational scenarios.
    """
    nodes = load_node_lookup()

    if scenario_id == 1:
        # Scenario 1: Normal Supply & Demand
        # Balanced corridor along GST road, standard fleet of 4 vans (250kg each)
        donors = [
            DonorInput("DON_01", nodes["DON_01"]["name"], nodes["DON_01"]["lat"], nodes["DON_01"]["lon"], "Cooked_Meals", quantity_kg=60.0, preparation_time_hours_ago=1.0, ambient_temp_c=30.0, storage_type="Insulated Container"),
            DonorInput("DON_02", nodes["DON_02"]["name"], nodes["DON_02"]["lat"], nodes["DON_02"]["lon"], "Cooked_Meals", quantity_kg=50.0, preparation_time_hours_ago=1.5, ambient_temp_c=31.0, storage_type="Insulated Container"),
            DonorInput("DON_03", nodes["DON_03"]["name"], nodes["DON_03"]["lat"], nodes["DON_03"]["lon"], "Cooked_Meals", quantity_kg=80.0, preparation_time_hours_ago=1.0, ambient_temp_c=30.0, storage_type="Insulated Container"),
            DonorInput("DON_04", nodes["DON_04"]["name"], nodes["DON_04"]["lat"], nodes["DON_04"]["lon"], "Bakery_Pastry", quantity_kg=70.0, preparation_time_hours_ago=3.0, ambient_temp_c=29.0, storage_type="Ambient Storage"),
            DonorInput("DON_05", nodes["DON_05"]["name"], nodes["DON_05"]["lat"], nodes["DON_05"]["lon"], "Cooked_Meals", quantity_kg=90.0, preparation_time_hours_ago=2.0, ambient_temp_c=32.0, storage_type="Insulated Container"),
            DonorInput("DON_06", nodes["DON_06"]["name"], nodes["DON_06"]["lat"], nodes["DON_06"]["lon"], "Fresh_Produce", quantity_kg=85.0, preparation_time_hours_ago=4.0, ambient_temp_c=28.0, storage_type="Ambient Storage")
        ]
        ngos = [
            NGOInput("REC_01", nodes["REC_01"]["name"], nodes["REC_01"]["lat"], nodes["REC_01"]["lon"], daily_demand_kg=75.0, storage_capacity_kg=150.0, vulnerability_weight=1.8),
            NGOInput("REC_02", nodes["REC_02"]["name"], nodes["REC_02"]["lat"], nodes["REC_02"]["lon"], daily_demand_kg=65.0, storage_capacity_kg=120.0, vulnerability_weight=1.9),
            NGOInput("REC_03", nodes["REC_03"]["name"], nodes["REC_03"]["lat"], nodes["REC_03"]["lon"], daily_demand_kg=110.0, storage_capacity_kg=220.0, vulnerability_weight=2.0),
            NGOInput("REC_04", nodes["REC_04"]["name"], nodes["REC_04"]["lat"], nodes["REC_04"]["lon"], daily_demand_kg=55.0, storage_capacity_kg=110.0, vulnerability_weight=1.7),
            NGOInput("REC_05", nodes["REC_05"]["name"], nodes["REC_05"]["lat"], nodes["REC_05"]["lon"], daily_demand_kg=90.0, storage_capacity_kg=260.0, vulnerability_weight=1.9),
            NGOInput("REC_07", nodes["REC_07"]["name"], nodes["REC_07"]["lat"], nodes["REC_07"]["lon"], daily_demand_kg=60.0, storage_capacity_kg=140.0, vulnerability_weight=1.5)
        ]
        vehicles = [
            VehicleInput("VEH_01", "Tata Ace 01", capacity_kg=250.0),
            VehicleInput("VEH_02", "Tata Ace 02", capacity_kg=250.0),
            VehicleInput("VEH_03", "Tata Ace 03", capacity_kg=250.0),
            VehicleInput("VEH_04", "Tata Ace 04", capacity_kg=250.0)
        ]
        return OperationalScenario(
            scenario_id="SCENARIO_01_NORMAL_OPERATIONS",
            description="Normal supply and demand operations along GST road corridor with standard 4-vehicle fleet",
            donors=donors,
            ngos=ngos,
            vehicles=vehicles
        )

    elif scenario_id == 2:
        # Scenario 2: Severe Food Scarcity
        # Low surplus (85kg total), high demand (480kg). Tests fair rationing & deficit allocation.
        donors = [
            DonorInput("DON_01", nodes["DON_01"]["name"], nodes["DON_01"]["lat"], nodes["DON_01"]["lon"], "Cooked_Meals", quantity_kg=45.0, preparation_time_hours_ago=1.0, ambient_temp_c=30.0, storage_type="Insulated Container"),
            DonorInput("DON_02", nodes["DON_02"]["name"], nodes["DON_02"]["lat"], nodes["DON_02"]["lon"], "Dairy_Paneer", quantity_kg=40.0, preparation_time_hours_ago=2.0, ambient_temp_c=30.0, storage_type="Insulated Container")
        ]
        ngos = [
            NGOInput("REC_01", nodes["REC_01"]["name"], nodes["REC_01"]["lat"], nodes["REC_01"]["lon"], daily_demand_kg=80.0, storage_capacity_kg=150.0, vulnerability_weight=1.8),
            NGOInput("REC_02", nodes["REC_02"]["name"], nodes["REC_02"]["lat"], nodes["REC_02"]["lon"], daily_demand_kg=90.0, storage_capacity_kg=120.0, vulnerability_weight=1.9),
            NGOInput("REC_03", nodes["REC_03"]["name"], nodes["REC_03"]["lat"], nodes["REC_03"]["lon"], daily_demand_kg=120.0, storage_capacity_kg=220.0, vulnerability_weight=2.0),
            NGOInput("REC_04", nodes["REC_04"]["name"], nodes["REC_04"]["lat"], nodes["REC_04"]["lon"], daily_demand_kg=70.0, storage_capacity_kg=110.0, vulnerability_weight=1.7),
            NGOInput("REC_06", nodes["REC_06"]["name"], nodes["REC_06"]["lat"], nodes["REC_06"]["lon"], daily_demand_kg=60.0, storage_capacity_kg=180.0, vulnerability_weight=1.6),
            NGOInput("REC_07", nodes["REC_07"]["name"], nodes["REC_07"]["lat"], nodes["REC_07"]["lon"], daily_demand_kg=60.0, storage_capacity_kg=140.0, vulnerability_weight=1.5)
        ]
        vehicles = [
            VehicleInput("VEH_01", "Tata Ace 01", capacity_kg=200.0),
            VehicleInput("VEH_02", "Tata Ace 02", capacity_kg=200.0)
        ]
        return OperationalScenario(
            scenario_id="SCENARIO_02_SEVERE_SCARCITY",
            description="Severe food scarcity: surplus (85kg) far below demand (480kg). Evaluates PAPS 2.0 fair deficit allocation",
            donors=donors,
            ngos=ngos,
            vehicles=vehicles
        )

    elif scenario_id == 3:
        # Scenario 3: Abundant Food Supply
        # High supply (1,050kg across all 8 donors), moderate demand (550kg). Tests storage guardrails and excess tracking.
        donors = [
            DonorInput(f"DON_{i:02d}", nodes[f"DON_{i:02d}"]["name"], nodes[f"DON_{i:02d}"]["lat"], nodes[f"DON_{i:02d}"]["lon"],
                       "Cooked_Meals" if i % 2 == 1 else "Fresh_Produce",
                       quantity_kg=120.0 + i * 5.0, preparation_time_hours_ago=1.0, ambient_temp_c=29.0, storage_type="Insulated Container")
            for i in range(1, 9)
        ]
        ngos = [
            NGOInput("REC_01", nodes["REC_01"]["name"], nodes["REC_01"]["lat"], nodes["REC_01"]["lon"], daily_demand_kg=70.0, storage_capacity_kg=80.0, vulnerability_weight=1.8),
            NGOInput("REC_02", nodes["REC_02"]["name"], nodes["REC_02"]["lat"], nodes["REC_02"]["lon"], daily_demand_kg=60.0, storage_capacity_kg=70.0, vulnerability_weight=1.9),
            NGOInput("REC_03", nodes["REC_03"]["name"], nodes["REC_03"]["lat"], nodes["REC_03"]["lon"], daily_demand_kg=120.0, storage_capacity_kg=140.0, vulnerability_weight=2.0),
            NGOInput("REC_04", nodes["REC_04"]["name"], nodes["REC_04"]["lat"], nodes["REC_04"]["lon"], daily_demand_kg=50.0, storage_capacity_kg=60.0, vulnerability_weight=1.7),
            NGOInput("REC_05", nodes["REC_05"]["name"], nodes["REC_05"]["lat"], nodes["REC_05"]["lon"], daily_demand_kg=110.0, storage_capacity_kg=130.0, vulnerability_weight=1.9),
            NGOInput("REC_07", nodes["REC_07"]["name"], nodes["REC_07"]["lat"], nodes["REC_07"]["lon"], daily_demand_kg=60.0, storage_capacity_kg=70.0, vulnerability_weight=1.5)
        ]
        vehicles = [
            VehicleInput("VEH_01", "Heavy Van 01", capacity_kg=350.0),
            VehicleInput("VEH_02", "Heavy Van 02", capacity_kg=350.0),
            VehicleInput("VEH_03", "Heavy Van 03", capacity_kg=350.0),
            VehicleInput("VEH_04", "Heavy Van 04", capacity_kg=350.0)
        ]
        return OperationalScenario(
            scenario_id="SCENARIO_03_ABUNDANT_SUPPLY",
            description="Abundant supply (1050kg) exceeding total NGO demand (470kg). Verifies that storage capacity limits are respected",
            donors=donors,
            ngos=ngos,
            vehicles=vehicles
        )

    elif scenario_id == 4:
        # Scenario 4: High-Priority NGO Demand
        # Highly asymmetric vulnerability weights: REC_03 (2.0) and REC_08 (2.0) vs REC_07 (1.1).
        donors = [
            DonorInput("DON_01", nodes["DON_01"]["name"], nodes["DON_01"]["lat"], nodes["DON_01"]["lon"], "Cooked_Meals", quantity_kg=90.0, preparation_time_hours_ago=1.0, ambient_temp_c=30.0, storage_type="Insulated Container"),
            DonorInput("DON_03", nodes["DON_03"]["name"], nodes["DON_03"]["lat"], nodes["DON_03"]["lon"], "Cooked_Meals", quantity_kg=110.0, preparation_time_hours_ago=1.0, ambient_temp_c=30.0, storage_type="Insulated Container"),
            DonorInput("DON_05", nodes["DON_05"]["name"], nodes["DON_05"]["lat"], nodes["DON_05"]["lon"], "Dairy_Paneer", quantity_kg=80.0, preparation_time_hours_ago=1.5, ambient_temp_c=30.0, storage_type="Insulated Container")
        ]
        ngos = [
            NGOInput("REC_03", nodes["REC_03"]["name"], nodes["REC_03"]["lat"], nodes["REC_03"]["lon"], daily_demand_kg=120.0, storage_capacity_kg=220.0, vulnerability_weight=2.0),
            NGOInput("REC_08", nodes["REC_08"]["name"], nodes["REC_08"]["lat"], nodes["REC_08"]["lon"], daily_demand_kg=140.0, storage_capacity_kg=320.0, vulnerability_weight=2.0),
            NGOInput("REC_04", nodes["REC_04"]["name"], nodes["REC_04"]["lat"], nodes["REC_04"]["lon"], daily_demand_kg=60.0, storage_capacity_kg=110.0, vulnerability_weight=1.5),
            NGOInput("REC_07", nodes["REC_07"]["name"], nodes["REC_07"]["lat"], nodes["REC_07"]["lon"], daily_demand_kg=80.0, storage_capacity_kg=140.0, vulnerability_weight=1.1)
        ]
        vehicles = [
            VehicleInput("VEH_01", "Tata Ace 01", capacity_kg=250.0),
            VehicleInput("VEH_02", "Tata Ace 02", capacity_kg=250.0)
        ]
        return OperationalScenario(
            scenario_id="SCENARIO_04_HIGH_PRIORITY_DEMAND",
            description="Asymmetric NGO vulnerability prioritization (w=2.0 vs w=1.1). Verifies priority-weighted fair allocation",
            donors=donors,
            ngos=ngos,
            vehicles=vehicles
        )

    elif scenario_id == 5:
        # Scenario 5: Perishable Cooked Meals (High Heat Stress)
        # Hot ambient temp (34°C), short elapsed margin (2.0 to 2.5h RSL). Tests Arrhenius inference & urgency interleaving.
        donors = [
            DonorInput("DON_01", nodes["DON_01"]["name"], nodes["DON_01"]["lat"], nodes["DON_01"]["lon"], "Cooked_Meals", quantity_kg=75.0, preparation_time_hours_ago=2.5, ambient_temp_c=34.0, storage_type="Insulated Container"),
            DonorInput("DON_02", nodes["DON_02"]["name"], nodes["DON_02"]["lat"], nodes["DON_02"]["lon"], "Cooked_Meals", quantity_kg=65.0, preparation_time_hours_ago=2.2, ambient_temp_c=34.0, storage_type="Insulated Container"),
            DonorInput("DON_03", nodes["DON_03"]["name"], nodes["DON_03"]["lat"], nodes["DON_03"]["lon"], "Cooked_Meals", quantity_kg=85.0, preparation_time_hours_ago=2.0, ambient_temp_c=34.0, storage_type="Insulated Container"),
            DonorInput("DON_05", nodes["DON_05"]["name"], nodes["DON_05"]["lat"], nodes["DON_05"]["lon"], "Cooked_Meals", quantity_kg=90.0, preparation_time_hours_ago=2.5, ambient_temp_c=34.0, storage_type="Insulated Container")
        ]
        ngos = [
            NGOInput("REC_01", nodes["REC_01"]["name"], nodes["REC_01"]["lat"], nodes["REC_01"]["lon"], daily_demand_kg=80.0, storage_capacity_kg=150.0, vulnerability_weight=1.8),
            NGOInput("REC_02", nodes["REC_02"]["name"], nodes["REC_02"]["lat"], nodes["REC_02"]["lon"], daily_demand_kg=75.0, storage_capacity_kg=120.0, vulnerability_weight=1.9),
            NGOInput("REC_04", nodes["REC_04"]["name"], nodes["REC_04"]["lat"], nodes["REC_04"]["lon"], daily_demand_kg=70.0, storage_capacity_kg=110.0, vulnerability_weight=1.7),
            NGOInput("REC_07", nodes["REC_07"]["name"], nodes["REC_07"]["lat"], nodes["REC_07"]["lon"], daily_demand_kg=90.0, storage_capacity_kg=140.0, vulnerability_weight=1.5)
        ]
        vehicles = [
            VehicleInput("VEH_01", "Speed Rescue 01", capacity_kg=250.0),
            VehicleInput("VEH_02", "Speed Rescue 02", capacity_kg=250.0)
        ]
        return OperationalScenario(
            scenario_id="SCENARIO_05_PERISHABLE_COOKED_MEALS",
            description="Ultra-perishable cooked meals under high ambient heat (34°C). Tests Arrhenius shelf-life & urgency interleaving",
            donors=donors,
            ngos=ngos,
            vehicles=vehicles
        )

    elif scenario_id == 6:
        # Scenario 6: Storage Capacity Bottlenecks
        # Recipient shelters with very small storage limits (25kg to 40kg). Tests storage cap enforcement.
        donors = [
            DonorInput("DON_01", nodes["DON_01"]["name"], nodes["DON_01"]["lat"], nodes["DON_01"]["lon"], "Cooked_Meals", quantity_kg=90.0, preparation_time_hours_ago=1.0, ambient_temp_c=30.0, storage_type="Insulated Container"),
            DonorInput("DON_04", nodes["DON_04"]["name"], nodes["DON_04"]["lat"], nodes["DON_04"]["lon"], "Bakery_Pastry", quantity_kg=80.0, preparation_time_hours_ago=2.0, ambient_temp_c=29.0, storage_type="Ambient Storage")
        ]
        ngos = [
            NGOInput("REC_01", nodes["REC_01"]["name"], nodes["REC_01"]["lat"], nodes["REC_01"]["lon"], daily_demand_kg=60.0, storage_capacity_kg=35.0, vulnerability_weight=1.8),
            NGOInput("REC_02", nodes["REC_02"]["name"], nodes["REC_02"]["lat"], nodes["REC_02"]["lon"], daily_demand_kg=50.0, storage_capacity_kg=30.0, vulnerability_weight=1.9),
            NGOInput("REC_04", nodes["REC_04"]["name"], nodes["REC_04"]["lat"], nodes["REC_04"]["lon"], daily_demand_kg=45.0, storage_capacity_kg=25.0, vulnerability_weight=1.7),
            NGOInput("REC_07", nodes["REC_07"]["name"], nodes["REC_07"]["lat"], nodes["REC_07"]["lon"], daily_demand_kg=40.0, storage_capacity_kg=30.0, vulnerability_weight=1.5)
        ]
        vehicles = [
            VehicleInput("VEH_01", "Tata Ace 01", capacity_kg=200.0)
        ]
        return OperationalScenario(
            scenario_id="SCENARIO_06_STORAGE_BOTTLENECK",
            description="Severe NGO storage capacity bottlenecks (25-35kg). Verifies that storage capacity limits are never breached",
            donors=donors,
            ngos=ngos,
            vehicles=vehicles
        )

    elif scenario_id == 7:
        # Scenario 7: Vehicle Capacity Limitations
        # Small vehicle fleet (single mini van of 60kg capacity) facing 220kg of demand.
        donors = [
            DonorInput("DON_01", nodes["DON_01"]["name"], nodes["DON_01"]["lat"], nodes["DON_01"]["lon"], "Cooked_Meals", quantity_kg=90.0, preparation_time_hours_ago=1.0, ambient_temp_c=30.0, storage_type="Insulated Container"),
            DonorInput("DON_03", nodes["DON_03"]["name"], nodes["DON_03"]["lat"], nodes["DON_03"]["lon"], "Cooked_Meals", quantity_kg=70.0, preparation_time_hours_ago=1.0, ambient_temp_c=30.0, storage_type="Insulated Container"),
            DonorInput("DON_05", nodes["DON_05"]["name"], nodes["DON_05"]["lat"], nodes["DON_05"]["lon"], "Bakery_Pastry", quantity_kg=60.0, preparation_time_hours_ago=3.0, ambient_temp_c=29.0, storage_type="Ambient Storage")
        ]
        ngos = [
            NGOInput("REC_01", nodes["REC_01"]["name"], nodes["REC_01"]["lat"], nodes["REC_01"]["lon"], daily_demand_kg=70.0, storage_capacity_kg=150.0, vulnerability_weight=1.8),
            NGOInput("REC_02", nodes["REC_02"]["name"], nodes["REC_02"]["lat"], nodes["REC_02"]["lon"], daily_demand_kg=80.0, storage_capacity_kg=120.0, vulnerability_weight=1.9),
            NGOInput("REC_03", nodes["REC_03"]["name"], nodes["REC_03"]["lat"], nodes["REC_03"]["lon"], daily_demand_kg=70.0, storage_capacity_kg=220.0, vulnerability_weight=2.0)
        ]
        vehicles = [
            VehicleInput("VEH_01", "Mini Van 01", capacity_kg=60.0)
        ]
        return OperationalScenario(
            scenario_id="SCENARIO_07_VEHICLE_CAPACITY_LIMITS",
            description="Severe vehicle capacity bottleneck (single 60kg van vs 220kg demand). Verifies capacity enforcement & unserved tracking",
            donors=donors,
            ngos=ngos,
            vehicles=vehicles
        )

    elif scenario_id == 8:
        # Scenario 8: Geographic Dispersion (Deep South to Far North)
        # DON_06 (Maraimalai Nagar) & DON_03 (Potheri) in South -> REC_05 (Pallavaram) & REC_08 (St. Thomas Mount) in Far North (>25km).
        donors = [
            DonorInput("DON_06", nodes["DON_06"]["name"], nodes["DON_06"]["lat"], nodes["DON_06"]["lon"], "Cooked_Meals", quantity_kg=70.0, preparation_time_hours_ago=1.0, ambient_temp_c=30.0, storage_type="Insulated Container"),
            DonorInput("DON_03", nodes["DON_03"]["name"], nodes["DON_03"]["lat"], nodes["DON_03"]["lon"], "Dairy_Paneer", quantity_kg=60.0, preparation_time_hours_ago=1.5, ambient_temp_c=30.0, storage_type="Insulated Container"),
            DonorInput("DON_01", nodes["DON_01"]["name"], nodes["DON_01"]["lat"], nodes["DON_01"]["lon"], "Fresh_Produce", quantity_kg=80.0, preparation_time_hours_ago=2.0, ambient_temp_c=29.0, storage_type="Ambient Storage")
        ]
        ngos = [
            NGOInput("REC_05", nodes["REC_05"]["name"], nodes["REC_05"]["lat"], nodes["REC_05"]["lon"], daily_demand_kg=90.0, storage_capacity_kg=260.0, vulnerability_weight=1.9),
            NGOInput("REC_08", nodes["REC_08"]["name"], nodes["REC_08"]["lat"], nodes["REC_08"]["lon"], daily_demand_kg=120.0, storage_capacity_kg=320.0, vulnerability_weight=2.0)
        ]
        vehicles = [
            VehicleInput("VEH_01", "Highway Van 01", capacity_kg=250.0),
            VehicleInput("VEH_02", "Highway Van 02", capacity_kg=250.0)
        ]
        return OperationalScenario(
            scenario_id="SCENARIO_08_GEOGRAPHIC_DISPERSION",
            description="Geographic dispersion across outer urban corridor (>25km cross-zone). Tests transit time, safety buffer & shift limits",
            donors=donors,
            ngos=ngos,
            vehicles=vehicles
        )

    elif scenario_id == 9:
        # Scenario 9: Road Disruption (GST Road Detour)
        # Road disruption between DON_04 (Guduvanchery) and REC_04 (Tambaram). Dynamic detour routing.
        donors = [
            DonorInput("DON_01", nodes["DON_01"]["name"], nodes["DON_01"]["lat"], nodes["DON_01"]["lon"], "Cooked_Meals", quantity_kg=60.0, preparation_time_hours_ago=1.0, ambient_temp_c=30.0, storage_type="Insulated Container"),
            DonorInput("DON_04", nodes["DON_04"]["name"], nodes["DON_04"]["lat"], nodes["DON_04"]["lon"], "Cooked_Meals", quantity_kg=75.0, preparation_time_hours_ago=1.5, ambient_temp_c=31.0, storage_type="Insulated Container"),
            DonorInput("DON_05", nodes["DON_05"]["name"], nodes["DON_05"]["lat"], nodes["DON_05"]["lon"], "Bakery_Pastry", quantity_kg=70.0, preparation_time_hours_ago=2.0, ambient_temp_c=29.0, storage_type="Ambient Storage")
        ]
        ngos = [
            NGOInput("REC_02", nodes["REC_02"]["name"], nodes["REC_02"]["lat"], nodes["REC_02"]["lon"], daily_demand_kg=65.0, storage_capacity_kg=120.0, vulnerability_weight=1.9),
            NGOInput("REC_03", nodes["REC_03"]["name"], nodes["REC_03"]["lat"], nodes["REC_03"]["lon"], daily_demand_kg=70.0, storage_capacity_kg=220.0, vulnerability_weight=2.0),
            NGOInput("REC_04", nodes["REC_04"]["name"], nodes["REC_04"]["lat"], nodes["REC_04"]["lon"], daily_demand_kg=70.0, storage_capacity_kg=110.0, vulnerability_weight=1.7)
        ]
        vehicles = [
            VehicleInput("VEH_01", "Tata Ace 01", capacity_kg=250.0),
            VehicleInput("VEH_02", "Tata Ace 02", capacity_kg=250.0)
        ]
        return OperationalScenario(
            scenario_id="SCENARIO_09_ROAD_DISRUPTION",
            description="Road network disruption between DON_04 and REC_04 requiring dynamic detour routing",
            donors=donors,
            ngos=ngos,
            vehicles=vehicles,
            road_disruption_pair=("DON_04", "REC_04")
        )

    elif scenario_id == 10:
        # Scenario 10: Missing or Invalid Input Data (Validation Stress Test)
        # Contains deliberately invalid items: negative quantity, unverified NGO, invalid lat/lon.
        donors = [
            DonorInput("DON_01", nodes["DON_01"]["name"], nodes["DON_01"]["lat"], nodes["DON_01"]["lon"], "Cooked_Meals", quantity_kg=50.0, preparation_time_hours_ago=1.0, ambient_temp_c=30.0, storage_type="Insulated Container"),
            DonorInput("DON_INVALID", "Invalid Donor", 95.0, 80.0, "Cooked_Meals", quantity_kg=-20.0, preparation_time_hours_ago=-1.0)
        ]
        ngos = [
            NGOInput("REC_01", nodes["REC_01"]["name"], nodes["REC_01"]["lat"], nodes["REC_01"]["lon"], daily_demand_kg=60.0, storage_capacity_kg=150.0, vulnerability_weight=1.8),
            NGOInput("REC_UNVERIFIED", "Unverified Shelter", 12.85, 80.05, daily_demand_kg=50.0, storage_capacity_kg=-50.0, is_verified=False)
        ]
        vehicles = [
            VehicleInput("VEH_01", "Tata Ace 01", capacity_kg=-100.0)
        ]
        return OperationalScenario(
            scenario_id="SCENARIO_10_INVALID_DATA_STRESS",
            description="Deliberately corrupt input data to verify typed validation and graceful error handling",
            donors=donors,
            ngos=ngos,
            vehicles=vehicles
        )

    else:
        raise ValueError(f"Unknown scenario ID: {scenario_id}. Choose between 1 and 10.")
