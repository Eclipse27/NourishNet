"""Tests for the opt-in research flags (min drop size, shift limit during insertion).

Both default to False so the audited Phase D numbers are unchanged; these tests
check that (a) defaults reproduce the audited CSV and (b) the flags do what they say.
"""

import copy

import pytest

from src.pipeline.orchestrator import NourishNetIntegratedPipeline
from src.pipeline.scenarios import get_scenario
from src.routing.engine import PerishabilityAwareRoutingEngine
from src.routing.models import ShipmentRequest, Vehicle


@pytest.fixture(scope="module")
def default_s1():
    return NourishNetIntegratedPipeline().run(get_scenario(1))


def test_defaults_reproduce_audited_s1(default_s1):
    m = default_s1.integrated_metrics
    assert m["shipment_safe_delivered_kg"] == pytest.approx(291.09, abs=0.01)
    assert m["jains_fairness_index"] == pytest.approx(0.9974, abs=1e-4)


def test_default_has_sub_minimum_drop(default_s1):
    """Documents the audited behaviour: min_drop_size_kg=5 is not applied by default."""
    small = [a.allocated_kg for a in default_s1.stage_2_allocation.allocations if a.allocated_kg < 5.0]
    assert small, "expected at least one sub-5 kg drop in audited S1 (e.g. 2.87 kg)"


def test_min_drop_flag_removes_small_drops(default_s1):
    res = NourishNetIntegratedPipeline(enforce_min_drop_size=True).run(get_scenario(1))
    small_default = [a for a in default_s1.stage_2_allocation.allocations if a.allocated_kg < 5.0]
    small_flag = [a for a in res.stage_2_allocation.allocations if a.allocated_kg < 5.0]
    # Remaining sub-5 kg drops are only those that top up an NGO's last unmet kilograms.
    assert len(small_flag) < len(small_default)
    assert not any(abs(a.allocated_kg - 2.87) < 1e-6 for a in small_flag)
    assert res.invariants_verified["mass_conservation"]


def _req(i, donor, ngo, kg=10.0, rsl=20.0):
    return ShipmentRequest(
        request_id=f"SHIP_{i:03d}", donor_id=donor, donor_name=donor, donor_lat=0, donor_lon=0,
        recipient_id=ngo, recipient_name=ngo, recipient_lat=0, recipient_lon=0,
        food_category="Packaged_Pantry", quantity_kg=kg, remaining_shelf_life_hours=rsl)


def test_shift_flag_enforced_during_insertion():
    # Long-lived food spread over far-apart sites with one van and a 2-hour shift.
    reqs = [_req(1, "DON_08", "REC_01"), _req(2, "DON_06", "REC_08"), _req(3, "DON_05", "REC_06")]
    veh = [Vehicle(vehicle_id="VEH_01", name="van", capacity_kg=250, max_shift_hours=2.0)]
    loose = PerishabilityAwareRoutingEngine().solve("p", copy.deepcopy(reqs), veh)
    strict = PerishabilityAwareRoutingEngine(enforce_shift_limit=True).solve("p", copy.deepcopy(reqs), veh)
    assert max(r.total_duration_min for r in loose.routes) > 120.0
    assert all(r.total_duration_min <= 120.0 + 1e-6 for r in strict.routes)
    assert len(strict.unserved_requests) >= 1


def test_shift_flag_is_noop_when_shift_is_generous():
    reqs = [_req(1, "DON_01", "REC_07"), _req(2, "DON_02", "REC_02")]
    veh = [Vehicle(vehicle_id="VEH_01", name="van", capacity_kg=250, max_shift_hours=8.0)]
    a = PerishabilityAwareRoutingEngine().solve("p", copy.deepcopy(reqs), veh)
    b = PerishabilityAwareRoutingEngine(enforce_shift_limit=True).solve("p", copy.deepcopy(reqs), veh)
    assert a.total_distance_km == b.total_distance_km
    assert len(a.served_requests) == len(b.served_requests) == 2
