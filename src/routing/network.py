"""NetworkX road graph manager and topological disruption simulator."""

import os
import networkx as nx
import pandas as pd
from typing import Dict, List, Tuple, Optional
from src.routing.distance_matrix import DistanceMatrixManager


class ChennaiRoadNetwork:
    """Represents the 17-node Chennai road network using NetworkX."""

    def __init__(
        self,
        nodes_csv: str = "data/processed/chennai_rescue_nodes_clean.csv",
        distance_manager: Optional[DistanceMatrixManager] = None
    ):
        self.nodes_csv = nodes_csv
        self.dm = distance_manager or DistanceMatrixManager()
        self.graph = nx.DiGraph()
        self.node_info: Dict[str, Dict] = {}

        self._build_graph()

    def _build_graph(self):
        """Construct directed road network graph from verified Chennai nodes."""
        if not os.path.exists(self.nodes_csv):
            return

        df = pd.read_csv(self.nodes_csv)
        for _, row in df.iterrows():
            nid = row["node_id"]
            self.node_info[nid] = {
                "name": row["name"],
                "node_type": row["node_type"],
                "lat": float(row["lat"]),
                "lon": float(row["lon"]),
                "capacity_kg": float(row["capacity_kg"]),
                "priority_weight": float(row["priority_weight"]),
                "zone": row.get("zone", "General")
            }
            self.graph.add_node(
                nid,
                name=row["name"],
                type=row["node_type"],
                lat=float(row["lat"]),
                lon=float(row["lon"]),
                capacity=float(row["capacity_kg"])
            )

        # Add directed edges between all node pairs using road metrics
        node_ids = list(self.node_info.keys())
        for u in node_ids:
            for v in node_ids:
                if u != v:
                    d_km = self.dm.get_distance_km(u, v)
                    t_min = self.dm.get_duration_min(u, v)
                    self.graph.add_edge(u, v, weight=d_km, duration_min=t_min, is_active=True)

    def apply_disruption(self, blocked_edges: List[Tuple[str, str]]):
        """
        Simulate road disruption by removing or heavily penalizing selected road segments.
        (E.g., GST road construction or flooding).
        """
        for u, v in blocked_edges:
            if self.graph.has_edge(u, v):
                # Mark as inactive or assign high penalty
                self.graph[u][v]["is_active"] = False
                self.graph[u][v]["weight"] = 999.0
                self.graph[u][v]["duration_min"] = 999.0

    def restore_network(self):
        """Restore all edges to original road metrics."""
        self._build_graph()

    def get_shortest_path_distance(self, u: str, v: str) -> float:
        """Find road shortest path distance considering active network state."""
        try:
            return nx.shortest_path_length(self.graph, source=u, target=v, weight="weight")
        except (nx.NetworkXNoPath, nx.NodeNotFound):
            return 999.0

    def get_shortest_path_duration(self, u: str, v: str) -> float:
        """Find road shortest path duration considering active network state."""
        try:
            return nx.shortest_path_length(self.graph, source=u, target=v, weight="duration_min")
        except (nx.NetworkXNoPath, nx.NodeNotFound):
            return 999.0

