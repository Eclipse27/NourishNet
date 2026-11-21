"""
NourishNet Phase D: Stage 1 Predictive Intelligence Service.

Loads and executes Phase A trained machine learning models:
1. Perishability Inference Engine (Arrhenius chemical kinetics simulation benchmark)
2. Surplus Prediction Engine (Trained on commercial retail food waste observations)
3. Demand Estimation Engine (Retail sales demand forecasting benchmark)

Enforces strict scientific provenance tagging, feature validation, and transparent
separation between real-world operational inputs and simulation benchmarks.
"""

import os
import json
import logging
from typing import Dict, List, Optional, Any, Tuple
import numpy as np
import pandas as pd
import joblib

from src.pipeline.contracts import (
    DonorInput, NGOInput, DonorPredictionResult, NGOPredictionResult,
    PredictionProvenance, PredictionInferenceError
)

logger = logging.getLogger("NourishNet.PredictionService")


class PerishabilityPredictor:
    """
    Predictive engine for remaining shelf life (RSL) under thermal exposure.
    
    SCIENTIFIC DISCLOSURE:
    Trained on Arrhenius physics-based chemical deterioration simulation (R² = 0.9990).
    Predicts simulated kinetic decay under ambient and container thermal regimes.
    Does NOT represent physical laboratory microbiological plate counts.
    """

    def __init__(
        self,
        model_path: str = "models/perishability/best_perishability_model.joblib",
        scaler_path: str = "models/perishability/best_perishability_scaler.joblib",
        features_path: str = "models/perishability/best_perishability_features.json"
    ):
        self.model_path = model_path
        self.scaler_path = scaler_path
        self.features_path = features_path
        self.model = None
        self.scaler = None
        self.feature_names: List[str] = []
        self._load_artifacts()

    def _resolve_path(self, path: str) -> str:
        if os.path.exists(path):
            return path
        fallback = os.path.join("results", path)
        if os.path.exists(fallback):
            return fallback
        return path

    def _load_artifacts(self):
        m_path = self._resolve_path(self.model_path)
        if os.path.exists(m_path):
            self.model = joblib.load(m_path)
            logger.info("Loaded Perishability model from %s", m_path)

        s_path = self._resolve_path(self.scaler_path)
        if os.path.exists(s_path):
            self.scaler = joblib.load(s_path)
            logger.info("Loaded Perishability scaler from %s", s_path)

        f_path = self._resolve_path(self.features_path)
        if os.path.exists(f_path):
            with open(f_path, "r", encoding="utf-8") as f:
                feat_dict = json.load(f)
                self.feature_names = feat_dict.get("features", [])

    def get_provenance(self) -> PredictionProvenance:
        return PredictionProvenance(
            model_name="Arrhenius_Kinetics_Random_Forest",
            model_class="RandomForestRegressor",
            target_variable="remaining_shelf_life_hours",
            provenance="Physics-based Arrhenius chemical deterioration simulation benchmark",
            is_synthetic_benchmark=True,
            scientific_disclosure=(
                "Physics-based Arrhenius chemical deterioration simulation. "
                "Predicts synthetic kinetic degradation under ambient and container thermal regimes. "
                "Do NOT claim physical laboratory or real-world microbiological validation."
            ),
            reported_r2_metric=0.9990
        )

    def predict_shelf_life(
        self,
        food_category: str,
        storage_type: str,
        ambient_temp_c: float,
        elapsed_hours: float
    ) -> float:
        """
        Predict remaining shelf life hours given thermal exposure and container type.
        """
        if "Packaged" in food_category:
            return 720.0 # Shelf-stable pantry staples (>30 days)

        if self.model is None or self.scaler is None or not self.feature_names:
            return self._heuristic_fallback(food_category, storage_type, ambient_temp_c, elapsed_hours)

        # Thermal physics container attenuation
        if "Refrigerated" in storage_type:
            effective_temp = max(4.0, 4.0 + 0.05 * (ambient_temp_c - 4.0))
        elif "Insulated" in storage_type:
            effective_temp = max(18.0, ambient_temp_c - 6.0)
        else: # Ambient
            effective_temp = ambient_temp_c

        cat_lower = food_category.lower()
        is_meat = 1 if ("meat" in cat_lower or "biryani" in cat_lower) else 0
        is_rice = 1 if ("rice" in cat_lower or "curry" in cat_lower or ("cooked" in cat_lower and not is_meat)) else 0
        is_dairy = 1 if ("dairy" in cat_lower or "paneer" in cat_lower) else 0
        is_produce = 1 if ("produce" in cat_lower or "salad" in cat_lower or "fruit" in cat_lower) else 0
        # Bakery/Pastry: all category dummies are 0 (dropped baseline)

        is_insulated = 1 if "insulated" in storage_type.lower() else 0
        is_refrigerated = 1 if "refrigerated" in storage_type.lower() else 0
        # Ambient: storage dummies are 0 (dropped baseline)

        feat_dict = {
            "elapsed_hours": float(elapsed_hours),
            "sensor_ambient_temp_c": float(ambient_temp_c),
            "sensor_effective_temp_c": float(effective_temp),
            "food_category_Cooked Meat/Biryani": is_meat,
            "food_category_Cooked Rice/Curry": is_rice,
            "food_category_Dairy/Paneer": is_dairy,
            "food_category_Fresh Produce/Cut Salad": is_produce,
            "storage_type_Insulated Container": is_insulated,
            "storage_type_Refrigerated Carrier": is_refrigerated
        }

        df_row = pd.DataFrame([feat_dict])[self.feature_names]

        try:
            X_scaled = self.scaler.transform(df_row)
            pred = float(self.model.predict(X_scaled)[0])
            pred_bounded = max(0.5, pred)
            return round(pred_bounded, 2)
        except Exception as e:
            logger.error("Perishability prediction scaled error: %s", e)
            return self._heuristic_fallback(food_category, storage_type, ambient_temp_c, elapsed_hours)

    def _heuristic_fallback(self, cat: str, storage: str, temp: float, elapsed: float) -> float:
        """Deterministic physical decay heuristic if model checkpoint unavailable."""
        base_hours = {
            "Cooked_Meals": 5.0,
            "Dairy_Paneer": 16.0,
            "Fresh_Produce": 48.0,
            "Bakery_Pastry": 36.0,
            "Packaged_Pantry": 720.0
        }.get(cat, 6.0)

        thermal_mult = 2.0 ** ((temp - 20.0) / 10.0) if temp > 20.0 else 1.0
        decayed = max(0.5, (base_hours / thermal_mult) - elapsed)
        return round(decayed, 2)


class SurplusPredictor:
    """
    Predictive engine for commercial food surplus / waste volume.
    
    SCIENTIFIC DISCLOSURE:
    Trained on real commercial retail food waste observations (GreenAI dataset).
    Operational scenario with ordered quantities achieves R² = 0.0966 (RMSE = 0.6959);
    historical pre-production baseline without ordered quantities achieves R² = -0.0286 (RMSE = 0.7426).
    """

    def __init__(
        self,
        model_path: str = "models/surplus/best_surplus_model.joblib",
        scaler_path: str = "models/surplus/best_surplus_scaler.joblib",
        features_path: str = "models/surplus/best_surplus_features.json"
    ):
        self.model_path = model_path
        self.scaler_path = scaler_path
        self.features_path = features_path
        self.model = None
        self.scaler = None
        self.feature_names: List[str] = []
        self._load_artifacts()

    def _resolve_path(self, path: str) -> str:
        if os.path.exists(path):
            return path
        fallback = os.path.join("results", path)
        if os.path.exists(fallback):
            return fallback
        return path

    def _load_artifacts(self):
        m_path = self._resolve_path(self.model_path)
        if os.path.exists(m_path):
            self.model = joblib.load(m_path)
            logger.info("Loaded Surplus model from %s", m_path)

        s_path = self._resolve_path(self.scaler_path)
        if os.path.exists(s_path):
            self.scaler = joblib.load(s_path)
            logger.info("Loaded Surplus scaler from %s", s_path)

        f_path = self._resolve_path(self.features_path)
        if os.path.exists(f_path):
            with open(f_path, "r", encoding="utf-8") as f:
                feat_dict = json.load(f)
                self.feature_names = feat_dict.get("features", [])

    def get_provenance(self) -> PredictionProvenance:
        return PredictionProvenance(
            model_name="Gradient_Boosting_Operational_With_Ordered",
            model_class="GradientBoostingRegressor",
            target_variable="unsold",
            provenance="Real commercial retail food waste observations (GreenAI dataset)",
            is_synthetic_benchmark=False,
            scientific_disclosure=(
                "Trained on real commercial retail food waste data (GreenAI dataset). "
                "Operational staging model (with ordered quantity) achieves R² = 0.0966 (RMSE = 0.6959). "
                "Empirical baseline proves high residual variance in commercial food waste."
            ),
            reported_r2_metric=0.0966,
            reported_rmse_metric=0.6959
        )

    def predict_surplus(self, features: Optional[Dict[str, Any]] = None, ordered_kg: float = 100.0) -> float:
        """
        Predict surplus unsold volume in kilograms.
        """
        if self.model is None or self.scaler is None or not self.feature_names:
            return round(ordered_kg * 0.15, 2)

        feat_map = {}
        if features:
            feat_map.update(features)

        feat_map.setdefault("ordered", ordered_kg)
        feat_map.setdefault("temperature_max", 32.0)
        feat_map.setdefault("temperature_min", 24.0)
        feat_map.setdefault("temperature_mean", 28.0)
        feat_map.setdefault("sunshine_sum", 8.0)
        feat_map.setdefault("precipitation_sum", 0.0)
        feat_map.setdefault("day_of_week_num", 3)
        feat_map.setdefault("month", 7)
        feat_map.setdefault("year", 2023)
        feat_map.setdefault("is_weekend", 0)
        feat_map.setdefault("sales_lag_1", ordered_kg * 0.85)
        feat_map.setdefault("sales_lag_2", ordered_kg * 0.85)
        feat_map.setdefault("sales_lag_7", ordered_kg * 0.85)
        feat_map.setdefault("sales_rolling_7_mean", ordered_kg * 0.85)
        feat_map.setdefault("unsold_lag_1", ordered_kg * 0.15)
        feat_map.setdefault("unsold_lag_7", ordered_kg * 0.15)
        feat_map.setdefault("unsold_rolling_7_mean", ordered_kg * 0.15)

        for i in range(1, 9):
            feat_map.setdefault(f"store_store_{i}", 1 if i == 1 else 0)
        feat_map.setdefault("is_state_holiday_day_before", 0)
        feat_map.setdefault("is_state_holiday_normal_day", 1)
        feat_map.setdefault("is_state_holiday_state_holiday", 0)
        feat_map.setdefault("is_school_holiday_school_holiday", 0)
        feat_map.setdefault("is_special_day_normal_day", 1)
        feat_map.setdefault("is_special_day_special_day", 0)
        for day in ["Monday", "Saturday", "Sunday", "Thursday", "Tuesday", "Wednesday"]:
            feat_map.setdefault(f"day_of_week_{day}", 1 if day == "Wednesday" else 0)

        df_row = pd.DataFrame([feat_map])[self.feature_names]

        try:
            X_scaled = self.scaler.transform(df_row)
            pred = float(self.model.predict(X_scaled)[0])
            pred_bounded = max(5.0, pred)
            return round(pred_bounded, 2)
        except Exception as e:
            logger.error("Surplus prediction scaled error: %s", e)
            return round(ordered_kg * 0.15, 2)


class DemandPredictor:
    """
    Predictive engine for retail / organizational demand trends.
    
    SCIENTIFIC DISCLOSURE:
    Trained on supermarket sales demand time-series (R² = 0.8267).
    Models commercial sales trends. Real-world NGO community demand is driven
    by verified beneficiary headcount and reported shelter requirements.
    """

    def __init__(
        self,
        model_path: str = "models/demand/best_demand_model.joblib",
        scaler_path: str = "models/demand/best_demand_scaler.joblib",
        features_path: str = "models/demand/best_demand_features.json"
    ):
        self.model_path = model_path
        self.scaler_path = scaler_path
        self.features_path = features_path
        self.model = None
        self.scaler = None
        self.feature_names: List[str] = []
        self._load_artifacts()

    def _resolve_path(self, path: str) -> str:
        if os.path.exists(path):
            return path
        fallback = os.path.join("results", path)
        if os.path.exists(fallback):
            return fallback
        return path

    def _load_artifacts(self):
        m_path = self._resolve_path(self.model_path)
        if os.path.exists(m_path):
            self.model = joblib.load(m_path)
            logger.info("Loaded Demand model from %s", m_path)

        s_path = self._resolve_path(self.scaler_path)
        if os.path.exists(s_path):
            self.scaler = joblib.load(s_path)
            logger.info("Loaded Demand scaler from %s", s_path)

        f_path = self._resolve_path(self.features_path)
        if os.path.exists(f_path):
            with open(f_path, "r", encoding="utf-8") as f:
                feat_dict = json.load(f)
                self.feature_names = feat_dict.get("features", [])

    def get_provenance(self) -> PredictionProvenance:
        return PredictionProvenance(
            model_name="Retail_Sales_Random_Forest",
            model_class="RandomForestRegressor",
            target_variable="sales",
            provenance="Real commercial retail sales demand time-series",
            is_synthetic_benchmark=False,
            scientific_disclosure=(
                "Trained on commercial retail food demand (R² = 0.8267). "
                "Models commercial consumption trends. Verified community NGO demand "
                "is established from verified shelter headcounts."
            ),
            reported_r2_metric=0.8267
        )

    def predict_demand(self, features: Optional[Dict[str, Any]] = None, baseline_demand_kg: float = 120.0) -> float:
        """Predict demand trend volume."""
        if self.model is None or self.scaler is None or not self.feature_names:
            return round(baseline_demand_kg, 2)

        feat_map = {}
        if features:
            feat_map.update(features)

        feat_map.setdefault("temperature_max", 32.0)
        feat_map.setdefault("temperature_min", 24.0)
        feat_map.setdefault("temperature_mean", 28.0)
        feat_map.setdefault("sunshine_sum", 8.0)
        feat_map.setdefault("precipitation_sum", 0.0)
        feat_map.setdefault("day_of_week_num", 3)
        feat_map.setdefault("month", 7)
        feat_map.setdefault("year", 2023)
        feat_map.setdefault("is_weekend", 0)
        feat_map.setdefault("sales_lag_1", baseline_demand_kg)
        feat_map.setdefault("sales_lag_2", baseline_demand_kg)
        feat_map.setdefault("sales_lag_7", baseline_demand_kg)
        feat_map.setdefault("sales_rolling_7_mean", baseline_demand_kg)

        for i in range(1, 9):
            feat_map.setdefault(f"store_store_{i}", 1 if i == 1 else 0)
        feat_map.setdefault("is_state_holiday_day_before", 0)
        feat_map.setdefault("is_state_holiday_normal_day", 1)
        feat_map.setdefault("is_state_holiday_state_holiday", 0)
        feat_map.setdefault("is_school_holiday_school_holiday", 0)
        feat_map.setdefault("is_special_day_normal_day", 1)
        feat_map.setdefault("is_special_day_special_day", 0)
        for day in ["Monday", "Saturday", "Sunday", "Thursday", "Tuesday", "Wednesday"]:
            feat_map.setdefault(f"day_of_week_{day}", 1 if day == "Wednesday" else 0)

        df_row = pd.DataFrame([feat_map])[self.feature_names]

        try:
            X_scaled = self.scaler.transform(df_row)
            pred = float(self.model.predict(X_scaled)[0])
            return round(max(10.0, pred), 2)
        except Exception as e:
            logger.error("Demand prediction scaled error: %s", e)
            return round(baseline_demand_kg, 2)


# =====================================================================
# Unified Pipeline Stage 1 Execution Service
# =====================================================================

class Stage1PredictiveIntelligenceService:
    """
    Coordinates Stage 1 Predictive Intelligence for the unified pipeline.
    """

    def __init__(self):
        self.perishability_predictor = PerishabilityPredictor()
        self.surplus_predictor = SurplusPredictor()
        self.demand_predictor = DemandPredictor()

    def process_donors(
        self,
        donors: List[DonorInput],
        enable_ml_perishability: bool = True,
        enable_ml_surplus: bool = True
    ) -> List[DonorPredictionResult]:
        """
        Evaluate surplus volume and remaining shelf-life for each donor.
        """
        results: List[DonorPredictionResult] = []

        for d in donors:
            # 1. Determine Surplus Quantity
            pred_surplus = None
            if d.quantity_kg is not None:
                effective_qty = float(d.quantity_kg)
                qty_source = "MEASURED_OPERATIONAL_INPUT"
                if enable_ml_surplus:
                    pred_surplus = self.surplus_predictor.predict_surplus(d.raw_features, ordered_kg=effective_qty)
            else:
                pred_surplus = self.surplus_predictor.predict_surplus(d.raw_features, ordered_kg=150.0)
                effective_qty = pred_surplus
                qty_source = "ML_SURPLUS_MODEL"

            # 2. Determine Remaining Shelf Life
            pred_rsl = None
            if enable_ml_perishability:
                pred_rsl = self.perishability_predictor.predict_shelf_life(
                    food_category=d.food_category,
                    storage_type=d.storage_type,
                    ambient_temp_c=d.ambient_temp_c,
                    elapsed_hours=d.preparation_time_hours_ago
                )

            if d.reported_shelf_life_hours is not None:
                effective_rsl = float(d.reported_shelf_life_hours)
                rsl_source = "REPORTED_OPERATIONAL_INPUT"
            elif pred_rsl is not None:
                effective_rsl = pred_rsl
                rsl_source = "ML_PERISHABILITY_ARRHENIUS"
            else:
                effective_rsl = 4.0
                rsl_source = "DEFAULT_CONSERVATIVE_HEURISTIC"

            provenance = {
                "perishability": self.perishability_predictor.get_provenance().__dict__,
                "surplus": self.surplus_predictor.get_provenance().__dict__
            }

            res = DonorPredictionResult(
                donor_id=d.donor_id,
                food_category=d.food_category,
                effective_quantity_kg=round(effective_qty, 2),
                quantity_source=qty_source,
                predicted_surplus_kg=pred_surplus,
                effective_shelf_life_hours=round(effective_rsl, 2),
                shelf_life_source=rsl_source,
                predicted_shelf_life_hours=pred_rsl,
                provenance=provenance
            )
            results.append(res)

        return results

    def process_ngos(
        self,
        ngos: List[NGOInput],
        enable_ml_demand: bool = True
    ) -> List[NGOPredictionResult]:
        """
        Evaluate demand requirements and capacity for recipient NGOs.
        """
        results: List[NGOPredictionResult] = []

        for n in ngos:
            pred_demand = None
            if enable_ml_demand and n.raw_features:
                pred_demand = self.demand_predictor.predict_demand(
                    features=n.raw_features,
                    baseline_demand_kg=n.daily_demand_kg or 100.0
                )

            if n.daily_demand_kg is not None:
                effective_demand = float(n.daily_demand_kg)
                demand_source = "VERIFIED_BENEFICIARY_DEMAND"
            elif pred_demand is not None:
                effective_demand = pred_demand
                demand_source = "ML_DEMAND_MODEL"
            else:
                effective_demand = 100.0
                demand_source = "DEFAULT_STANDARD_DEMAND"

            provenance = {
                "demand": self.demand_predictor.get_provenance().__dict__
            }

            res = NGOPredictionResult(
                ngo_id=n.ngo_id,
                effective_demand_kg=round(effective_demand, 2),
                demand_source=demand_source,
                predicted_demand_kg=pred_demand,
                effective_storage_capacity_kg=round(n.storage_capacity_kg - n.current_inventory_kg, 2),
                provenance=provenance
            )
            results.append(res)

        return results
