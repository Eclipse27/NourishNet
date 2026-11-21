"""Road network distance and duration matrix manager."""

import os
import math
import pandas as pd
from typing import Dict, Tuple, Optional


class DistanceMatrixManager:
    """Manages road network distances and durations across the Chennai 17-node topology."""

    def __init__(
        self,
        distance_csv: str = "results/phase_c/matrices/chennai_road_distance_matrix_km.csv",
        duration_csv: str = "results/phase_c/matrices/chennai_road_duration_matrix_min.csv",
        haversine_csv: str = "data/processed/chennai_rescue_distance_matrix.csv"
    ):
        self.distance_csv = distance_csv
        self.duration_csv = duration_csv
        self.haversine_csv = haversine_csv

        self.dist_matrix: Dict[str, Dict[str, float]] = {}
        self.dur_matrix: Dict[str, Dict[str, float]] = {}
        self.haversine_matrix: Dict[str, Dict[str, float]] = {}

        self._load_matrices()

    def _load_matrices(self):
        """Load OpenStreetMap road matrices and fallback Haversine matrix."""
        # 1. Load road distances (km)
        if os.path.exists(self.distance_csv):
            df_dist = pd.read_csv(self.distance_csv, index_col=0)
            for r in df_dist.index:
                self.dist_matrix[r] = df_dist.loc[r].to_dict()

        # 2. Load road durations (minutes)
        if os.path.exists(self.duration_csv):
            df_dur = pd.read_csv(self.duration_csv, index_col=0)
            for r in df_dur.index:
                self.dur_matrix[r] = df_dur.loc[r].to_dict()

        # 3. Load straight-line Haversine
        if os.path.exists(self.haversine_csv):
            df_hav = pd.read_csv(self.haversine_csv, index_col="node_id")
            for r in df_hav.index:
                self.haversine_matrix[r] = df_hav.loc[r].to_dict()

    def get_distance_km(self, origin: str, destination: str) -> float:
        """Return road distance in kilometers between origin and destination."""
        if origin == destination:
            return 0.0
        if origin in self.dist_matrix and destination in self.dist_matrix[origin]:
            return float(self.dist_matrix[origin][destination])
        # Fallback to Haversine with median circuity 1.166
        if origin in self.haversine_matrix and destination in self.haversine_matrix[origin]:
            return round(float(self.haversine_matrix[origin][destination]) * 1.166, 3)
        return 10.0 # conservative default

    def get_duration_min(self, origin: str, destination: str) -> float:
        """Return road travel duration in minutes between origin and destination."""
        if origin == destination:
            return 0.0
        if origin in self.dur_matrix and destination in self.dur_matrix[origin]:
            return float(self.dur_matrix[origin][destination])
        # Fallback: distance / 25 km/h * 60 min
        dist_km = self.get_distance_km(origin, destination)
        return round((dist_km / 25.0) * 60.0, 2)

    def get_circuity_factor(self, origin: str, destination: str) -> float:
        """Calculate road circuity factor (road distance / Haversine distance)."""
        if origin == destination:
            return 1.0
        road_d = self.get_distance_km(origin, destination)
        hav_d = (
            self.haversine_matrix.get(origin, {}).get(destination)
            if origin in self.haversine_matrix else None
        )
        if hav_d and hav_d > 0.001:
            return round(road_d / hav_d, 3)
        return 1.0

