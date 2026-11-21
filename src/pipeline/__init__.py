"""
NourishNet Pipeline Package.

Integrates Predictive Intelligence (Phase A), PAPS 2.0 Fair Food Allocation (Phase B),
and PA-VRP Geospatial Vehicle Routing (Phase C) into a unified execution engine.
"""

from src.pipeline.contracts import (
    DonorInput, NGOInput, VehicleInput, OperationalScenario,
    PipelineError, SchemaValidationError, PredictionInferenceError,
    AllocationContractError, RoutingContractError,
    DonorPredictionResult, NGOPredictionResult, PredictionProvenance
)
from src.pipeline.prediction_service import (
    PerishabilityPredictor, SurplusPredictor, DemandPredictor,
    Stage1PredictiveIntelligenceService
)
from src.pipeline.orchestrator import (
    NourishNetIntegratedPipeline, IntegratedPipelineResult
)
from src.pipeline.scenarios import get_scenario
from src.pipeline.baselines import BaselinePipelineRunner

__all__ = [
    "DonorInput",
    "NGOInput",
    "VehicleInput",
    "OperationalScenario",
    "PipelineError",
    "SchemaValidationError",
    "PredictionInferenceError",
    "AllocationContractError",
    "RoutingContractError",
    "DonorPredictionResult",
    "NGOPredictionResult",
    "PredictionProvenance",
    "PerishabilityPredictor",
    "SurplusPredictor",
    "DemandPredictor",
    "Stage1PredictiveIntelligenceService",
    "NourishNetIntegratedPipeline",
    "IntegratedPipelineResult",
    "get_scenario",
    "BaselinePipelineRunner",
]

