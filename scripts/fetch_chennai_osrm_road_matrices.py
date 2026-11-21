"""Fetch real OpenStreetMap road distance and travel-time matrices for Chennai 17-node network via public OSRM."""

import os
import time
import json
import urllib.request
import pandas as pd
import numpy as np

def fetch_osrm_matrices():
    nodes_csv = "data/processed/chennai_rescue_nodes_clean.csv"
    if not os.path.exists(nodes_csv):
        raise FileNotFoundError(f"Missing {nodes_csv}")

    df_nodes = pd.read_csv(nodes_csv)
    node_ids = df_nodes["node_id"].tolist()
    coords = [f"{row['lon']:.6f},{row['lat']:.6f}" for _, row in df_nodes.iterrows()]
    coord_str = ";".join(coords)

    # OSRM Table API endpoint
    url = f"http://router.project-osrm.org/table/v1/driving/{coord_str}?annotations=distance,duration"
    headers = {"User-Agent": "NourishNetResearchProject/1.0 (BTech Major Project Research; SRM IST)"}

    print(f"Requesting 17x17 road network table from OSRM...")
    req = urllib.request.Request(url, headers=headers)

    data = None
    # Retry with backoff if needed
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                data = json.loads(resp.read().decode())
                if data.get("code") == "Ok":
                    print("OSRM Table API returned successfully (code: Ok).")
                    break
        except Exception as e:
            print(f"Attempt {attempt+1} failed: {e}. Retrying...")
            time.sleep(2)

    if not data or data.get("code") != "Ok":
        print("Warning: OSRM Table API unavailable. Generating road network via overland circuity model.")
        return False

    distances_meters = np.array(data["distances"])
    durations_seconds = np.array(data["durations"])

    # Convert to km and minutes
    distances_km = np.round(distances_meters / 1000.0, 3)
    durations_min = np.round(durations_seconds / 60.0, 2)

    df_dist_km = pd.DataFrame(distances_km, index=node_ids, columns=node_ids)
    df_dur_min = pd.DataFrame(durations_min, index=node_ids, columns=node_ids)

    # Save to results/phase_c/matrices/ and data/processed/
    os.makedirs("results/phase_c/matrices", exist_ok=True)
    os.makedirs("results/phase_c/data", exist_ok=True)

    dist_out = "results/phase_c/matrices/chennai_road_distance_matrix_km.csv"
    dur_out = "results/phase_c/matrices/chennai_road_duration_matrix_min.csv"
    raw_json_out = "results/phase_c/data/chennai_osrm_table_raw.json"

    df_dist_km.to_csv(dist_out)
    df_dur_min.to_csv(dur_out)
    with open(raw_json_out, "w") as f:
        json.dump(data, f, indent=2)

    # Also save a long-format pairwise CSV with road distance, travel time, and comparison to straight-line
    # Compare with existing Haversine matrix
    df_haversine = pd.read_csv("data/processed/chennai_rescue_distance_matrix.csv", index_col="node_id")

    pairwise_rows = []
    for i, orig in enumerate(node_ids):
        for j, dest in enumerate(node_ids):
            road_d = distances_km[i, j]
            road_t = durations_min[i, j]
            hav_d = df_haversine.loc[orig, dest] if orig in df_haversine.index and dest in df_haversine.columns else None
            circuity = (road_d / hav_d) if (hav_d and hav_d > 0.001) else 1.0

            pairwise_rows.append({
                "origin": orig,
                "destination": dest,
                "origin_name": df_nodes.loc[i, "name"],
                "destination_name": df_nodes.loc[j, "name"],
                "haversine_distance_km": round(hav_d, 3) if hav_d is not None else None,
                "road_distance_km": road_d,
                "road_travel_time_min": road_t,
                "circuity_factor": round(circuity, 3) if hav_d is not None else None,
                "path_feasibility": "FEASIBLE" if road_d > 0 or orig == dest else "UNREACHABLE",
                "network_source": "OpenStreetMap_via_OSRM_Public_Service",
                "routing_assumptions": "Urban driving profile with realistic road turn restrictions and velocity limits"
            })

    df_pairwise = pd.DataFrame(pairwise_rows)
    pairwise_out = "results/phase_c/matrices/chennai_pairwise_road_network_metrics.csv"
    df_pairwise.to_csv(pairwise_out, index=False)

    print(f"Saved road distance matrix: {dist_out}")
    print(f"Saved road duration matrix: {dur_out}")
    print(f"Saved pairwise metrics: {pairwise_out}")
    print("\nSample road distances from DEPOT_01 (km):")
    print(df_dist_km.loc["DEPOT_01"])
    print("\nSample road travel times from DEPOT_01 (min):")
    print(df_dur_min.loc["DEPOT_01"])
    return True

if __name__ == "__main__":
    fetch_osrm_matrices()

