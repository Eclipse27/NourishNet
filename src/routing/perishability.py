"""Perishability evaluation and safe shelf-life margin calculation for routing."""

from typing import Dict, Tuple, Optional
from src.routing.models import ShipmentRequest


class PerishabilityEvaluator:
    """Evaluates perishability constraints and safe delivery margins."""

    def __init__(self, mandatory_safety_buffer_min: float = 60.0, high_risk_threshold_min: float = 180.0):
        self.mandatory_safety_buffer_min = mandatory_safety_buffer_min
        self.high_risk_threshold_min = high_risk_threshold_min

    def evaluate_shipment_feasibility(
        self,
        request: ShipmentRequest,
        delivery_timestamp_min: float,
        service_duration_min: float = 15.0
    ) -> Tuple[bool, float, str]:
        """
        Evaluate if a delivery timestamp meets the safe shelf-life constraint.

        Invariant:
            delivery_timestamp_min + service_duration_min + safety_buffer_min <= rsl_min

        Returns:
            (is_feasible, remaining_margin_min, explanation)
        """
        rsl_min = request.remaining_shelf_life_hours * 60.0
        handover_timestamp = delivery_timestamp_min + service_duration_min
        required_window = handover_timestamp + self.mandatory_safety_buffer_min

        remaining_margin = rsl_min - handover_timestamp

        if required_window > rsl_min:
            deficit = required_window - rsl_min
            return (
                False,
                remaining_margin,
                (f"Perishability violation: Handover ({handover_timestamp:.1f}m) + buffer "
                 f"({self.mandatory_safety_buffer_min}m) = {required_window:.1f}m exceeds RSL "
                 f"({rsl_min:.1f}m) by {deficit:.1f} minutes.")
            )

        is_high_risk = remaining_margin < self.high_risk_threshold_min
        status_note = "High expiry risk" if is_high_risk else "Safe comfortable margin"

        return (
            True,
            remaining_margin,
            f"Feasible delivery. Handover at {handover_timestamp:.1f}m with {remaining_margin:.1f}m safe margin ({status_note})."
        )

