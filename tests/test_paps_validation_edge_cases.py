"""Comprehensive mathematical edge cases and code quality test suite for PAPS 2.0."""

import unittest
import copy
from src.allocation.models import (
    NGO, Donation, FoodCategory, DietaryType, RejectionReason
)
from src.allocation.constraints import check_eligibility_and_compatibility
from src.allocation.engine import PAPS2AllocationEngine
from src.allocation.metrics import (
    compute_jains_fairness_index, compute_gini_coefficient, compute_hhi_concentration
)


class TestPAPSValidationEdgeCases(unittest.TestCase):
    """Test suite covering the 6 mathematical edge cases and code quality guarantees."""

    def test_case_1_equal_allocations(self):
        """Case 1: All NGOs receiving identical fulfillment ratios."""
        ratios = [0.5, 0.5, 0.5, 0.5]
        self.assertAlmostEqual(compute_jains_fairness_index(ratios), 1.0)
        self.assertAlmostEqual(compute_gini_coefficient(ratios), 0.0)
        self.assertAlmostEqual(compute_hhi_concentration(ratios), 0.25)

    def test_case_2_monopolistic_allocation(self):
        """Case 2: One NGO receives all food, other 3 receive zero."""
        ratios = [1.0, 0.0, 0.0, 0.0]
        self.assertAlmostEqual(compute_jains_fairness_index(ratios), 0.25) # 1/n
        self.assertAlmostEqual(compute_gini_coefficient(ratios), 0.75)
        self.assertAlmostEqual(compute_hhi_concentration(ratios), 1.0)

    def test_case_3_zero_supply_blackout(self):
        """Case 3: All NGOs receive zero (total supply failure)."""
        ratios = [0.0, 0.0, 0.0, 0.0]
        # Equal zero allocation is mathematically treated as equally unfulfilled (J=1.0)
        self.assertAlmostEqual(compute_jains_fairness_index(ratios), 1.0)
        self.assertAlmostEqual(compute_gini_coefficient(ratios), 0.0)
        self.assertAlmostEqual(compute_hhi_concentration(ratios), 0.0)

    def test_case_4_heterogeneous_demand_proportional_equity(self):
        """Case 4: Unequal demands with identical proportional fulfillment."""
        # NGO demands: [200, 100, 50, 50]
        # Allocations: [100, 50, 25, 25] -> all exactly 50% fulfilled
        ratios = [100.0/200.0, 50.0/100.0, 25.0/50.0, 25.0/50.0]
        raw_kg = [100.0, 50.0, 25.0, 25.0]

        # On fulfillment ratios: mathematically perfect equity
        self.assertAlmostEqual(compute_jains_fairness_index(ratios), 1.0)
        self.assertAlmostEqual(compute_gini_coefficient(ratios), 0.0)

        # On raw kg: penalizes larger shelters
        raw_jfi = compute_jains_fairness_index(raw_kg)
        self.assertLess(raw_jfi, 0.80)

    def test_case_5_unequal_storage_clamping(self):
        """Case 5: Storage capacity clamping creates legitimate disparity."""
        ratios = [0.2, 0.8, 0.8, 0.8]
        jfi = compute_jains_fairness_index(ratios)
        self.assertAlmostEqual(jfi, 0.8622, delta=0.001)
        self.assertAlmostEqual(compute_gini_coefficient(ratios), 0.1731, delta=0.001)

    def test_case_6_eligible_vs_ineligible_mixture(self):
        """Case 6: Mixture of eligible and ineligible NGOs."""
        # Across total population (including ineligible getting 0)
        ratios_all = [0.5, 0.5, 0.0, 0.0]
        self.assertAlmostEqual(compute_jains_fairness_index(ratios_all), 0.5)

        # Across eligible subset
        ratios_eligible = [0.5, 0.5]
        self.assertAlmostEqual(compute_jains_fairness_index(ratios_eligible), 1.0)

    def test_input_non_mutation(self):
        """Verify that passing NGO and Donation lists does not mutate caller's original objects."""
        original_ngo = NGO("REC_ORIG", "Original", 12.82, 80.04, daily_demand_kg=100.0, storage_capacity_kg=150.0)
        original_donation = Donation("DON_ORIG", "DON_01", "Donor", 12.82, 80.04, FoodCategory.COOKED_MEALS, DietaryType.VEGETARIAN, 100.0, 4.0)

        ngo_copy = copy.deepcopy(original_ngo)
        don_copy = copy.deepcopy(original_donation)

        engine = PAPS2AllocationEngine()
        engine.allocate("MUTATION_TEST", [original_donation], [original_ngo])

        # State of original input objects must remain identical
        self.assertEqual(original_ngo.current_inventory_kg, ngo_copy.current_inventory_kg)
        self.assertEqual(original_ngo.daily_demand_kg, ngo_copy.daily_demand_kg)
        self.assertEqual(original_donation.remaining_quantity_kg, don_copy.remaining_quantity_kg)

    def test_non_negative_allocations(self):
        """Verify that under no circumstances can an allocation record be negative."""
        ngo = NGO("REC_TEST", "Test NGO", 12.82, 80.04, daily_demand_kg=50.0, storage_capacity_kg=100.0)
        don = Donation("DON_TEST", "DON_01", "Donor", 12.82, 80.04, FoodCategory.COOKED_MEALS, DietaryType.VEGETARIAN, 50.0, 4.0)

        engine = PAPS2AllocationEngine()
        res = engine.allocate("NON_NEG_TEST", [don], [ngo])

        for a in res.allocations:
            self.assertGreaterEqual(a.allocated_kg, 0.0)
        self.assertGreaterEqual(res.total_allocated_kg, 0.0)
        self.assertGreaterEqual(res.total_unallocated_kg, 0.0)

    def test_deterministic_repeatability(self):
        """Verify that identical inputs with seed 42 produce identical outputs."""
        ngo1 = NGO("REC_01", "A", 12.82, 80.04, daily_demand_kg=100.0, storage_capacity_kg=150.0)
        ngo2 = NGO("REC_02", "B", 12.83, 80.05, daily_demand_kg=80.0, storage_capacity_kg=120.0)
        don = Donation("DON_01", "D1", "D", 12.82, 80.04, FoodCategory.COOKED_MEALS, DietaryType.VEGETARIAN, 90.0, 4.0)

        engine1 = PAPS2AllocationEngine(random_seed=42)
        res1 = engine1.allocate("DET_1", [don], [ngo1, ngo2])

        engine2 = PAPS2AllocationEngine(random_seed=42)
        res2 = engine2.allocate("DET_2", [don], [ngo1, ngo2])

        self.assertEqual(res1.total_allocated_kg, res2.total_allocated_kg)
        self.assertEqual(res1.jains_fairness_index, res2.jains_fairness_index)
        for a1, a2 in zip(res1.allocations, res2.allocations):
            self.assertEqual(a1.ngo_id, a2.ngo_id)
            self.assertEqual(a1.allocated_kg, a2.allocated_kg)


if __name__ == "__main__":
    unittest.main()

