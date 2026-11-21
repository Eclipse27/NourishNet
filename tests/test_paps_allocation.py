"""Unit tests for NourishNet PAPS 2.0 Fair Food Allocation Engine and Baselines."""

import unittest
from src.allocation.models import (
    NGO, Donation, FoodCategory, DietaryType, RejectionReason
)
from src.allocation.constraints import (
    check_eligibility_and_compatibility, haversine_distance_km
)
from src.allocation.engine import PAPS2AllocationEngine
from src.allocation.baselines import (
    run_fcfs_allocation, run_hpf_allocation, run_proportional_allocation
)
from src.allocation.metrics import (
    compute_jains_fairness_index, compute_gini_coefficient, compute_hhi_concentration
)
from src.allocation.interface import allocate_donations_api


class TestPAPSAllocation(unittest.TestCase):
    """Test suite covering constraints, algorithms, fairness metrics, and edge cases."""

    def setUp(self):
        # Sample NGOs based on Chennai topology
        self.ngo1 = NGO(
            ngo_id="REC_01",
            name="Care Center A",
            lat=12.82,
            lon=80.04,
            daily_demand_kg=100.0,
            storage_capacity_kg=150.0,
            vulnerability_weight=1.5,
            accepted_categories={FoodCategory.COOKED_MEALS.value, FoodCategory.BAKERY_PASTRY.value},
            accepted_dietary={DietaryType.VEGETARIAN.value, DietaryType.NON_VEGETARIAN.value}
        )
        self.ngo2 = NGO(
            ngo_id="REC_02",
            name="Shelter B (Strict Veg)",
            lat=12.83,
            lon=80.05,
            daily_demand_kg=80.0,
            storage_capacity_kg=120.0,
            vulnerability_weight=2.0,
            accepted_categories={FoodCategory.COOKED_MEALS.value, FoodCategory.FRESH_PRODUCE.value},
            accepted_dietary={DietaryType.VEGETARIAN.value}
        )
        self.ngo3 = NGO(
            ngo_id="REC_03",
            name="Distant Orphanage C",
            lat=13.00,
            lon=80.20, # ~25 km away
            daily_demand_kg=120.0,
            storage_capacity_kg=200.0,
            vulnerability_weight=1.9
        )

        self.donation_cooked = Donation(
            donation_id="DON_COOKED_01",
            donor_id="DON_01",
            donor_name="Tech Park Diner",
            donor_lat=12.82,
            donor_lon=80.04,
            food_category=FoodCategory.COOKED_MEALS,
            dietary_type=DietaryType.VEGETARIAN,
            quantity_kg=100.0,
            remaining_shelf_life_hours=4.0
        )

        self.donation_meat = Donation(
            donation_id="DON_MEAT_01",
            donor_id="DON_01",
            donor_name="Tech Park Diner",
            donor_lat=12.82,
            donor_lon=80.04,
            food_category=FoodCategory.COOKED_MEALS,
            dietary_type=DietaryType.NON_VEGETARIAN,
            quantity_kg=50.0,
            remaining_shelf_life_hours=3.5
        )

    def test_haversine_distance(self):
        """Test geographic distance calculation."""
        # SRM Kattankulathur (12.823, 80.0442) to Guduvanchery (12.847, 80.065) is approx 3.5 km
        dist = haversine_distance_km(12.823, 80.0442, 12.847, 80.065)
        self.assertAlmostEqual(dist, 3.49, delta=0.5)

    def test_dietary_compatibility_filtering(self):
        """Verify strict vegetarian NGO rejects non-vegetarian donation."""
        is_ok, reason, explanation, _, _ = check_eligibility_and_compatibility(
            self.ngo2, self.donation_meat, distance_km=2.0
        )
        self.assertFalse(is_ok)
        self.assertEqual(reason, RejectionReason.CATEGORY_INCOMPATIBLE)
        self.assertIn("conflicts with NGO", explanation)

    def test_perishability_transit_violation(self):
        """Verify urgent perishables cannot be sent beyond safe transit window."""
        urgent_donation = Donation(
            donation_id="DON_URGENT",
            donor_id="DON_01",
            donor_name="Diner",
            donor_lat=12.82,
            donor_lon=80.04,
            food_category=FoodCategory.COOKED_MEALS,
            dietary_type=DietaryType.VEGETARIAN,
            quantity_kg=40.0,
            remaining_shelf_life_hours=1.2 # Less than transit + safety margin for distant NGO
        )
        # Distant NGO (25 km -> ~1.5h transit + 1.0h margin = 2.5h > 1.2h)
        is_ok, reason, _, _, _ = check_eligibility_and_compatibility(
            self.ngo3, urgent_donation, distance_km=25.0
        )
        self.assertFalse(is_ok)
        self.assertEqual(reason, RejectionReason.PERISHABILITY_EXPIRED_IN_TRANSIT)

    def test_unverified_ngo_filtering(self):
        """Verify unverified NGO is cleanly excluded."""
        self.ngo1.is_verified = False
        is_ok, reason, _, _, _ = check_eligibility_and_compatibility(
            self.ngo1, self.donation_cooked, distance_km=1.0
        )
        self.assertFalse(is_ok)
        self.assertEqual(reason, RejectionReason.NOT_VERIFIED)

    def test_storage_capacity_constraint(self):
        """Verify allocation never exceeds remaining storage capacity."""
        self.ngo1.storage_capacity_kg = 30.0
        self.ngo1.current_inventory_kg = 0.0

        engine = PAPS2AllocationEngine()
        res = engine.allocate(
            "TEST_CYCLE_CAPACITY",
            [self.donation_cooked],
            [self.ngo1]
        )
        self.assertEqual(res.capacity_violations, 0)
        self.assertLessEqual(res.total_allocated_kg, 30.0)

    def test_demand_capping(self):
        """Verify allocation never exceeds requested demand."""
        self.ngo1.daily_demand_kg = 40.0
        big_donation = Donation(
            donation_id="DON_BIG",
            donor_id="DON_01",
            donor_name="Mega Caterer",
            donor_lat=12.82,
            donor_lon=80.04,
            food_category=FoodCategory.COOKED_MEALS,
            dietary_type=DietaryType.VEGETARIAN,
            quantity_kg=200.0,
            remaining_shelf_life_hours=5.0
        )
        engine = PAPS2AllocationEngine()
        res = engine.allocate("TEST_CYCLE_DEMAND", [big_donation], [self.ngo1])
        self.assertEqual(res.total_allocated_kg, 40.0)

    def test_scarcity_proportional_sharing(self):
        """Verify that in severe scarcity, PAPS 2.0 distributes food among eligible NGOs rather than monopolizing."""
        scarce_donation = Donation(
            donation_id="DON_SCARCE",
            donor_id="DON_01",
            donor_name="Diner",
            donor_lat=12.82,
            donor_lon=80.04,
            food_category=FoodCategory.COOKED_MEALS,
            dietary_type=DietaryType.VEGETARIAN,
            quantity_kg=50.0,
            remaining_shelf_life_hours=5.0
        )
        engine = PAPS2AllocationEngine()
        res = engine.allocate("TEST_SCARCITY", [scarce_donation], [self.ngo1, self.ngo2])

        # Both eligible NGOs should receive non-zero allocations
        rec_ids = {a.ngo_id for a in res.allocations if a.allocated_kg > 0}
        self.assertIn("REC_01", rec_ids)
        self.assertIn("REC_02", rec_ids)
        self.assertAlmostEqual(res.total_allocated_kg, 50.0, places=1)
        self.assertGreater(res.jains_fairness_index, 0.80)

    def test_multi_cycle_starvation_prevention(self):
        """Verify that an NGO starved in cycle 1 receives elevated priority and gets served in cycle 2."""
        engine = PAPS2AllocationEngine(beta_starvation=1.0, gamma_fairness_debt=2.0)

        # NGO A has very high priority, NGO B has lower priority
        ngo_a = NGO("NGO_A", "Priority High", 12.82, 80.04, daily_demand_kg=50.0, storage_capacity_kg=100.0, vulnerability_weight=2.0)
        ngo_b = NGO("NGO_B", "Priority Low", 12.82, 80.04, daily_demand_kg=50.0, storage_capacity_kg=100.0, vulnerability_weight=1.0)

        # Run HPF baseline: NGO A takes all 50 kg, NGO B gets 0 kg
        hpf_res = run_hpf_allocation("CYCLE_1_HPF", [Donation("D1", "DON", "D", 12.82, 80.04, FoodCategory.COOKED_MEALS, DietaryType.VEGETARIAN, 50.0, 5.0)], [ngo_a, ngo_b])
        ngo_b_alloc_hpf = sum(a.allocated_kg for a in hpf_res.allocations if a.ngo_id == "NGO_B")
        self.assertEqual(ngo_b_alloc_hpf, 0.0)

        # In PAPS 2.0, simulate cycle 1 where supply was tiny (20 kg) and only NGO A got it
        # Manually register starvation in engine history
        engine._update_ngo_history("NGO_A", 50.0, 50.0)
        engine._update_ngo_history("NGO_B", 50.0, 0.0) # NGO B starved!

        # In Cycle 2, another 50 kg arrives
        d2 = Donation("D2", "DON", "D", 12.82, 80.04, FoodCategory.COOKED_MEALS, DietaryType.VEGETARIAN, 50.0, 5.0)
        paps_res = engine.allocate("CYCLE_2_PAPS", [d2], [ngo_a, ngo_b])

        ngo_b_alloc_paps = sum(a.allocated_kg for a in paps_res.allocations if a.ngo_id == "NGO_B")
        # Starved NGO B must receive an allocation
        self.assertGreater(ngo_b_alloc_paps, 15.0)

    def test_fairness_metric_bounds(self):
        """Test mathematical bounds of Jain's index and Gini coefficient."""
        # Perfectly equal allocations
        equal = [0.5, 0.5, 0.5, 0.5]
        self.assertAlmostEqual(compute_jains_fairness_index(equal), 1.0)
        self.assertAlmostEqual(compute_gini_coefficient(equal), 0.0)
        self.assertAlmostEqual(compute_hhi_concentration(equal), 0.25)

        # Completely unequal (1 received all, 3 received nothing)
        unequal = [1.0, 0.0, 0.0, 0.0]
        self.assertAlmostEqual(compute_jains_fairness_index(unequal), 0.25) # 1/n = 0.25
        self.assertGreater(compute_gini_coefficient(unequal), 0.70)
        self.assertAlmostEqual(compute_hhi_concentration(unequal), 1.0)

    def test_api_interface(self):
        """Test the backend REST/gRPC dictionary entrypoint."""
        req = {
            "cycle_id": "API_TEST_01",
            "algorithm": "PAPS_2.0",
            "donations": [
                {
                    "donation_id": "D_API_01",
                    "donor_id": "DON_01",
                    "donor_name": "Bakery Hub",
                    "donor_lat": 12.82,
                    "donor_lon": 80.04,
                    "food_category": "Bakery_Pastry",
                    "dietary_type": "Vegetarian",
                    "quantity_kg": 60.0,
                    "remaining_shelf_life_hours": 24.0
                }
            ],
            "ngos": [
                {
                    "ngo_id": "NGO_01",
                    "name": "Community Home",
                    "lat": 12.83,
                    "lon": 80.05,
                    "daily_demand_kg": 50.0,
                    "storage_capacity_kg": 100.0,
                    "vulnerability_weight": 1.5
                }
            ]
        }
        res = allocate_donations_api(req)
        self.assertEqual(res["cycle_id"], "API_TEST_01")
        self.assertEqual(res["summary"]["total_allocated_kg"], 50.0)
        self.assertEqual(len(res["allocations"]), 1)
        self.assertEqual(res["summary"]["capacity_violations"], 0)


if __name__ == "__main__":
    unittest.main()

