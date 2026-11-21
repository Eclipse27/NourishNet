"""
NourishNet Phase D: Comprehensive Integration Test Suite.

Tests all 10 operational integration scenarios:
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

Verifies:
- Conservation of allocation mass.
- Invariant enforcement: storage capacities, vehicle limits, driver shift limits.
- Precedence: pickup before delivery.
- Zero modelled perishability violations.
- Transparent accounting of unserved food requests.
"""

import unittest
import copy
from src.pipeline.contracts import SchemaValidationError
from src.pipeline.orchestrator import NourishNetIntegratedPipeline
from src.pipeline.scenarios import get_scenario


class TestIntegratedPipeline(unittest.TestCase):
    """Test suite verifying end-to-end integration and mathematical invariants."""

    @classmethod
    def setUpClass(cls):
        cls.pipeline = NourishNetIntegratedPipeline()

    def test_01_normal_supply_and_demand(self):
        """Scenario 1: Standard operating conditions."""
        scen = get_scenario(1)
        res = self.pipeline.run(scen)
        self.assertIn(res.status, ["SUCCESS", "PARTIAL"])
        self.assertTrue(res.invariants_verified["mass_conservation"])
        self.assertTrue(res.invariants_verified["eligibility_and_compatibility"])
        self.assertTrue(res.invariants_verified["ngo_storage_capacity"])
        self.assertTrue(res.invariants_verified["pickup_before_delivery_precedence"])
        self.assertTrue(res.invariants_verified["vehicle_capacity_limits"])
        self.assertTrue(res.invariants_verified["driver_shift_duration_limits"])
        self.assertTrue(res.invariants_verified["zero_modelled_perishability_violations"])
        self.assertEqual(res.integrated_metrics["modelled_perishability_violations"], 0)
        self.assertGreater(res.integrated_metrics["safe_delivered_kg"], 0.0)

    def test_02_severe_food_scarcity(self):
        """Scenario 2: Low supply, high demand (fair deficit rationing)."""
        scen = get_scenario(2)
        res = self.pipeline.run(scen)
        self.assertIn(res.status, ["SUCCESS", "PARTIAL"])
        # All available supply should be allocated efficiently
        self.assertAlmostEqual(res.integrated_metrics["allocation_efficiency_pct"], 100.0, places=1)
        # Fairness index should be maintained high even under deficit
        self.assertGreater(res.integrated_metrics["jains_fairness_index"], 0.70)
        self.assertEqual(res.integrated_metrics["modelled_perishability_violations"], 0)

    def test_03_abundant_food_supply(self):
        """Scenario 3: Supply exceeds NGO demand and storage limits."""
        scen = get_scenario(3)
        res = self.pipeline.run(scen)
        self.assertIn(res.status, ["SUCCESS", "PARTIAL"])
        self.assertTrue(res.invariants_verified["ngo_storage_capacity"])
        # Allocated quantity cannot exceed total NGO demand
        self.assertLessEqual(
            res.integrated_metrics["total_allocated_kg"],
            res.integrated_metrics["total_demand_kg"] + 0.1
        )
        # Unallocated excess food must be transparently tracked
        self.assertGreater(res.stage_2_allocation.total_unallocated_kg, 0.0)

    def test_04_high_priority_ngo_demand(self):
        """Scenario 4: Beneficiary vulnerability prioritization."""
        scen = get_scenario(4)
        res = self.pipeline.run(scen)
        self.assertIn(res.status, ["SUCCESS", "PARTIAL"])
        self.assertTrue(res.invariants_verified["mass_conservation"])
        # High priority NGOs (REC_03, REC_08 with w=2.0) should receive allocations
        rec_ids_served = {a.ngo_id for a in res.stage_2_allocation.allocations if a.allocated_kg > 0}
        self.assertTrue("REC_03" in rec_ids_served or "REC_08" in rec_ids_served)

    def test_05_perishable_cooked_meals(self):
        """Scenario 5: Ultra-short shelf life under high ambient heat."""
        scen = get_scenario(5)
        res = self.pipeline.run(scen)
        self.assertIn(res.status, ["SUCCESS", "PARTIAL"])
        # Crucial guardrail: zero modelled perishability violations
        self.assertTrue(res.invariants_verified["zero_modelled_perishability_violations"])
        self.assertEqual(res.integrated_metrics["modelled_perishability_violations"], 0)

    def test_06_storage_capacity_bottlenecks(self):
        """Scenario 6: Very small NGO storage capacities (25-35kg)."""
        scen = get_scenario(6)
        res = self.pipeline.run(scen)
        self.assertIn(res.status, ["SUCCESS", "PARTIAL"])
        self.assertTrue(res.invariants_verified["ngo_storage_capacity"])
        # Verify no individual NGO receives more than its storage capacity
        ngo_cap_map = {n.ngo_id: n.storage_capacity_kg for n in scen.ngos}
        ngo_alloc_map = {}
        for a in res.stage_2_allocation.allocations:
            ngo_alloc_map[a.ngo_id] = ngo_alloc_map.get(a.ngo_id, 0.0) + a.allocated_kg
        for nid, total_alloc in ngo_alloc_map.items():
            self.assertLessEqual(total_alloc, ngo_cap_map[nid] + 0.01)

    def test_07_vehicle_capacity_limitations(self):
        """Scenario 7: Fleet constrained to 180kg total capacity."""
        scen = get_scenario(7)
        res = self.pipeline.run(scen)
        self.assertIn(res.status, ["SUCCESS", "PARTIAL"])
        self.assertTrue(res.invariants_verified["vehicle_capacity_limits"])
        self.assertEqual(res.integrated_metrics["capacity_violations"], 0)
        # Because fleet capacity is smaller than allocation, unserved shipments must be reported
        self.assertGreater(res.integrated_metrics["unserved_supply_kg"], 0.0)

    def test_08_geographic_dispersion(self):
        """Scenario 8: Wide distance (>25km cross-zone)."""
        scen = get_scenario(8)
        res = self.pipeline.run(scen)
        self.assertIn(res.status, ["SUCCESS", "PARTIAL"])
        self.assertTrue(res.invariants_verified["driver_shift_duration_limits"])
        self.assertTrue(res.invariants_verified["zero_modelled_perishability_violations"])
        # Route distance should reflect long travel (> 40 km)
        self.assertGreater(res.integrated_metrics["total_route_distance_km"], 40.0)

    def test_09_road_disruption(self):
        """Scenario 9: Dynamic road disruption detours."""
        scen = get_scenario(9)
        res = self.pipeline.run(scen)
        self.assertIn(res.status, ["SUCCESS", "PARTIAL"])
        self.assertTrue(res.invariants_verified["zero_modelled_perishability_violations"])
        self.assertTrue(res.invariants_verified["pickup_before_delivery_precedence"])
        self.assertTrue(any("disruption" in w.lower() for w in res.warnings))

    def test_10_invalid_data_validation(self):
        """Scenario 10: Explicit schema validation catches invalid inputs."""
        scen = get_scenario(10)
        with self.assertRaises(SchemaValidationError):
            self.pipeline.run(scen)


if __name__ == "__main__":
    unittest.main()

