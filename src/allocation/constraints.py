"""Eligibility, compatibility, and physical feasibility constraints for food rescue allocation."""

import math
from typing import Tuple, Optional
from src.allocation.models import NGO, Donation, RejectionReason


def haversine_distance_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculate Great-Circle distance in kilometers between two geographic coordinates."""
    r = 6371.0  # Earth mean radius in km
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    delta_phi = math.radians(lat2 - lat1)
    delta_lambda = math.radians(lon2 - lon1)

    a = (math.sin(delta_phi / 2.0) ** 2 +
         math.cos(phi1) * math.cos(phi2) * math.sin(delta_lambda / 2.0) ** 2)
    c = 2.0 * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))
    return r * c


def estimate_transit_time_hours(
    distance_km: float,
    average_urban_speed_kmh: float = 25.0,
    loading_unloading_buffer_hours: float = 0.5
) -> float:
    """Estimate transit + handling turnaround time in hours."""
    travel_time = distance_km / max(5.0, average_urban_speed_kmh)
    return travel_time + loading_unloading_buffer_hours


def check_eligibility_and_compatibility(
    ngo: NGO,
    donation: Donation,
    distance_km: Optional[float] = None,
    consumption_rate_kg_per_hour: float = 20.0,
    min_safety_margin_hours: float = 1.0
) -> Tuple[bool, RejectionReason, str, float, float]:
    """
    Evaluate hard eligibility, dietary compatibility, capacity, and shelf-life constraints.

    Returns:
        (is_feasible, rejection_reason, explanation, distance_km, estimated_transit_hours)
    """
    # 1. Active & verified status
    if not (ngo.is_active and ngo.is_verified):
        return (
            False,
            RejectionReason.NOT_VERIFIED,
            f"NGO '{ngo.name}' ({ngo.ngo_id}) is unverified or inactive.",
            0.0,
            0.0
        )

    # 2. Demand satisfaction
    if ngo.remaining_demand_kg <= 0.001:
        return (
            False,
            RejectionReason.DEMAND_ALREADY_SATISFIED,
            f"NGO '{ngo.name}' has no remaining unsatisfied demand for current cycle.",
            0.0,
            0.0
        )

    # 3. Storage capacity
    if ngo.remaining_storage_capacity_kg <= 0.001:
        return (
            False,
            RejectionReason.CAPACITY_EXCEEDED,
            f"NGO '{ngo.name}' has zero remaining storage/intake capacity.",
            0.0,
            0.0
        )

    # 4. Food category compatibility
    cat_val = donation.food_category.value
    if cat_val not in ngo.accepted_categories:
        return (
            False,
            RejectionReason.CATEGORY_INCOMPATIBLE,
            f"Food category '{cat_val}' is not in NGO '{ngo.name}' accepted category set {ngo.accepted_categories}.",
            0.0,
            0.0
        )

    # 5. Dietary restrictions
    diet_val = donation.dietary_type.value
    if (diet_val != "Any" and
        diet_val not in ngo.accepted_dietary and
        "Any" not in ngo.accepted_dietary):
        return (
            False,
            RejectionReason.CATEGORY_INCOMPATIBLE,
            f"Dietary type '{diet_val}' conflicts with NGO '{ngo.name}' accepted dietary preferences {ngo.accepted_dietary}.",
            0.0,
            0.0
        )

    # 6. Physical distance computation
    if distance_km is None:
        distance_km = haversine_distance_km(
            donation.donor_lat, donation.donor_lon,
            ngo.lat, ngo.lon
        )

    transit_hours = estimate_transit_time_hours(distance_km)

    # 7. Dynamic Perishability & Spoilage Feasibility
    # Food must arrive with sufficient time remaining to be distributed/consumed
    # Total required window = transit_hours + min_safety_margin_hours
    if transit_hours + min_safety_margin_hours > donation.remaining_shelf_life_hours:
        return (
            False,
            RejectionReason.PERISHABILITY_EXPIRED_IN_TRANSIT,
            (f"Perishability violation: Transit + safety window ({transit_hours:.2f}h + {min_safety_margin_hours:.2f}h = "
             f"{transit_hours + min_safety_margin_hours:.2f}h) exceeds remaining shelf life "
             f"({donation.remaining_shelf_life_hours:.2f}h) for distance {distance_km:.2f} km."),
            distance_km,
            transit_hours
        )

    safety_margin = donation.remaining_shelf_life_hours - transit_hours

    return (
        True,
        RejectionReason.NONE,
        f"Eligible and physically feasible with {safety_margin:.2f}h safety margin.",
        distance_km,
        transit_hours
    )

