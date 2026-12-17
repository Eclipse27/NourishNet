"""
Export audited research outputs to JSON for the Next.js web app.

Every number the web UI shows comes from a file written by this script. Inputs are
the audited CSVs under results/ and data/processed/ (read only) plus fresh runs of
the Phase D pipeline for the nine operational scenarios ("recorded runs"). After
re-running a scenario, the script checks the headline metrics against
results/phase_d/csv/phase_d_scenario_comparison.csv and aborts if they differ, so the
recorded runs shown in the UI are guaranteed to be the audited ones.

Usage (from the repository root):
    python scripts/export_frontend_data.py            # writes lib/generated/*.json
    python scripts/export_frontend_data.py --check    # verify committed JSON is current

Outputs (lib/generated/):
    sites.json            17 sites, generic display labels, OSRM distance/time matrices
    phase_d.json          scenario comparison (36 rows), summary (4 rows), ablation
    phase_c.json          routing scenario comparison (21 rows)
    models.json           ML metrics (shelf life, demand, surplus, clustering)
    paps.json             PAPS 2.0 baseline comparison and ablation
    recorded_runs.json    full plans (lots, allocations, shipments, routes, custody)
                          for scenarios 1-9, reproduced and checked against the CSV
    v2.json               optional new experiments from results/v2/ (if present)
    meta.json             generation time and SHA-256 of every source file
"""

import argparse
import csv
import hashlib
import json
import os
import sys
from datetime import datetime, timezone
from typing import Any, Dict, List

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)
os.chdir(ROOT)

from src.pipeline.display import SITE_DISPLAY, site_code, site_label  # noqa: E402

OUT_DIR = os.path.join(ROOT, "lib", "generated")
SOURCES: Dict[str, str] = {}


def _num(v: str) -> Any:
    if v is None:
        return None
    s = v.strip()
    if s == "":
        return None
    if s in ("True", "False"):
        return s == "True"
    try:
        f = float(s)
        return int(f) if f.is_integer() and "." not in s and "e" not in s.lower() else f
    except ValueError:
        return s


def read_csv(path: str) -> List[Dict[str, Any]]:
    with open(path, newline="", encoding="utf-8") as fh:
        data = fh.read()
    SOURCES[os.path.relpath(path, ROOT)] = hashlib.sha256(data.encode("utf-8")).hexdigest()
    rows = list(csv.DictReader(data.splitlines()))
    return [{k: _num(v) for k, v in r.items()} for r in rows]


def read_matrix(path: str) -> Dict[str, Dict[str, float]]:
    rows = read_csv(path)
    out = {}
    for r in rows:
        key = r.pop("") if "" in r else r.pop("node_id")
        out[key] = {k: float(v) for k, v in r.items()}
    return out


# ---------------------------------------------------------------------------
def export_sites() -> Dict[str, Any]:
    nodes = read_csv("data/processed/chennai_rescue_nodes_clean.csv")
    sites = []
    for n in nodes:
        sites.append({
            "node_id": n["node_id"],
            "code": site_code(n["node_id"]),
            "label": site_label(n["node_id"]),
            "type": n["node_type"],
            "lat": n["lat"],
            "lon": n["lon"],
            "capacity_kg": n["capacity_kg"],
            "priority_weight": n["priority_weight"],
            "zone": n["zone"],
        })
    missing = [s["node_id"] for s in sites if s["node_id"] not in SITE_DISPLAY]
    if missing:
        raise SystemExit(f"No generic display label for sites: {missing}")
    return {
        "sites": sites,
        "distance_km": read_matrix("results/phase_c/matrices/chennai_road_distance_matrix_km.csv"),
        "duration_min": read_matrix("results/phase_c/matrices/chennai_road_duration_matrix_min.csv"),
        "source": "data/processed/chennai_rescue_nodes_clean.csv; results/phase_c/matrices/*.csv (OSRM)",
    }


def export_phase_d() -> Dict[str, Any]:
    return {
        "scenario_comparison": read_csv("results/phase_d/csv/phase_d_scenario_comparison.csv"),
        "summary": read_csv("results/phase_d/csv/phase_d_summary_metrics.csv"),
        "comparability_summary": read_csv("results/phase_d/csv/phase_d_comparability_summary.csv"),
        "ablation": read_csv("results/phase_d/csv/phase_d_ablation_study.csv"),
        "reconciled_summary": read_csv("results/phase_d/final_audit/reconciled_benchmark_summary.csv"),
    }


def export_phase_c() -> Dict[str, Any]:
    return {"scenario_comparison": read_csv("results/phase_c/csv/phase_c_scenario_comparison.csv")}


def export_models() -> Dict[str, Any]:
    return {
        "perishability": read_csv("results/csv/final_perishability_metrics.csv"),
        "demand": read_csv("results/csv/final_demand_metrics.csv"),
        "surplus": read_csv("results/csv/final_surplus_metrics.csv"),
        "clustering": read_csv("results/csv/final_ngo_clustering_metrics.csv"),
        "verification": read_csv("results/csv/final_ml_verification_matrix.csv"),
    }


def export_paps() -> Dict[str, Any]:
    return {
        "baseline_comparison": read_csv("results/csv/paps_2_baseline_comparison.csv"),
        "ablation": read_csv("results/paps2_validation/paps2_ablation_results.csv"),
        "defaults": {"alpha": 1.0, "gamma": 1.5, "beta": 0.5, "kappa": 0.25, "epsilon": 0.05,
                     "source": "src/allocation/engine.py (calculate_paps_weight); orchestrator defaults"},
    }


DATASETS = [
    ("USDA FoodKeeper", "data/processed/foodkeeper_shelf_life_clean.csv", "Public domain", "PUBLIC",
     "Storage times per food category", "Shelf-life ranges, not measurements; used to anchor the synthetic decay model."),
    ("Green-AI Hub bakery sales", "data/processed/commercial_food_surplus_clean.csv", "MIT", "PUBLIC",
     "Demand and surplus forecasting", "One European bakery chain. Surplus signal is noisy (see Models)."),
    ("GiveFood food banks", "data/processed/foodbank_welfare_centers_clean.csv", "Open data", "PUBLIC",
     "NGO profile clusters", "UK food banks; profiles are transferred, not Indian NGOs."),
    ("Chennai GST Road sites", "data/processed/chennai_rescue_nodes_clean.csv", "CC-BY 4.0", "CURATED",
     "Depot, 8 donors, 8 NGOs; OSRM road matrix", "Locations real; capacities and priority weights assumed."),
    ("Arrhenius shelf-life set", "data/synthetic/dynamic_perishability_kinetics.csv", "Ours", "SYNTHETIC",
     "Training the shelf-life model", "The model learns the formula that generated the data. Fails on unseen categories."),
]


def export_datasets() -> List[Dict[str, Any]]:
    out = []
    for name, path, licence, origin, used_for, note in DATASETS:
        with open(path, newline="", encoding="utf-8") as fh:
            data = fh.read()
        SOURCES[path] = hashlib.sha256(data.encode("utf-8")).hexdigest()
        rows = list(csv.reader(data.splitlines()))
        out.append({"name": name, "path": path, "rows": len(rows) - 1, "cols": len(rows[0]),
                    "licence": licence, "origin": origin, "used_for": used_for, "note": note})
    return out


def export_v2() -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    candidates = {
        "allocator_router": "results/v2/allocator_router/allocator_router_matrix.csv",
        "allocator_router_summary": "results/v2/allocator_router/allocator_router_summary.csv",
        "stats_summary": "results/v2/stats/multiseed_summary.csv",
        "stats_tests": "results/v2/stats/wilcoxon_tests.csv",
        "scalability": "results/v2/scalability/scalability_runtime.csv",
        "ortools": "results/v2/ortools/ortools_comparison.csv",
        "min_drop": "results/v2/min_drop/min_drop_diff.csv",
        "shift_enforced": "results/v2/shift_enforced/shift_enforced_diff.csv",
    }
    for key, path in candidates.items():
        if os.path.exists(path):
            out[key] = read_csv(path)
    return out


# ---------------------------------------------------------------------------
def build_recorded_custody(run: Dict[str, Any]) -> Dict[str, List[Dict[str, Any]]]:
    """Deterministic custody chains for a recorded (replayed) run.

    Timestamps are relative minutes from dispatch ("T+12"), because the recorded
    runs have no wall-clock time. Events: POSTED and ALLOCATED at T+0, then
    PICKED_UP / DELIVERED at the router's planned arrival times.
    """
    from api.custody import append_event

    lots = {l["donor_id"]: l for l in run["lots"]}
    weights = {(a["donor_id"], a["ngo_id"]): a["weight"] for a in run["allocations"]}
    chains: Dict[str, List[Dict[str, Any]]] = {}
    for s in run["shipments"]:
        lot = lots.get(s["donor_id"], {})
        chain: List[Dict[str, Any]] = []
        chain.append(append_event(chain, s["code"], "POSTED", s["donor_code"], "T+0", {
            "lot_kg": lot.get("quantity_kg"), "category": s["food_category"],
            "shelf_life_hours": s["shelf_life_hours"]}))
        chain.append(append_event(chain, s["code"], "ALLOCATED", "PAPS 2.0", "T+0", {
            "ngo": s["ngo_code"], "kg": s["quantity_kg"],
            "weight": weights.get((s["donor_id"], s["ngo_id"]))}))
        if s["status"] != "HELD_BACK":
            chain.append(append_event(chain, s["code"], "PICKED_UP", s["vehicle_code"],
                                      f"T+{round(s['pickup_min'])}", {"kg": s["quantity_kg"]}))
            chain.append(append_event(chain, s["code"], "DELIVERED", s["vehicle_code"],
                                      f"T+{round(s['delivery_min'])}", {
                                          "kg": s["quantity_kg"],
                                          "spare_after_buffer_min": s["spare_after_buffer_min"]}))
        chains[s["code"]] = chain
    return chains


CHECK_COLUMNS = [
    ("shipment_safe_delivered_kg", "shipment_safe_delivered_kg"),
    ("plan_level_safe_delivered_kg", "plan_level_safe_delivered_kg"),
    ("jains_fairness_index", "jains_fairness_index"),
    ("gini_coefficient", "gini_coefficient"),
    ("total_allocated_kg", "allocated_kg"),
    ("unserved_allocated_kg", "unserved_allocated_kg"),
    ("total_route_distance_km", "route_distance_km"),
    ("total_route_duration_min", "route_duration_min"),
    ("safe_shipments_count", "safe_shipments_count"),
    ("unserved_shipments_count", "unserved_shipments_count"),
]


def _generic_names(obj: Any, names: Dict[str, str]) -> Any:
    """Replace research site names with their generic display labels in every string."""
    if isinstance(obj, dict):
        return {k: _generic_names(v, names) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_generic_names(v, names) for v in obj]
    if isinstance(obj, str):
        for raw, label in names.items():
            if raw in obj:
                obj = obj.replace(raw, label)
        return obj
    return obj


def export_recorded_runs(phase_d: Dict[str, Any]) -> Dict[str, Any]:
    from src.pipeline.orchestrator import NourishNetIntegratedPipeline
    from src.pipeline.scenarios import get_scenario
    from src.pipeline.serialization import serialize_pipeline_result

    audited = {r["scenario_id"]: r for r in phase_d["scenario_comparison"]
               if str(r["pipeline"]).startswith("Proposed")}
    pipe = NourishNetIntegratedPipeline()
    raw_names = {r["name"]: site_label(r["node_id"])
                 for r in read_csv(os.path.join(ROOT, "data/processed/chennai_rescue_nodes_clean.csv"))}
    runs = {}
    for sid in range(1, 10):
        scen = get_scenario(sid)
        res = pipe.run(scen, pipeline_id=f"RECORDED_S{sid}")
        run = serialize_pipeline_result(res, scen)
        ref = audited[scen.scenario_id]
        for mkey, ckey in CHECK_COLUMNS:
            got, want = run["metrics"][mkey], ref[ckey]
            if abs(float(got) - float(want)) > 0.011:
                raise SystemExit(
                    f"Recorded run S{sid} does not reproduce the audited CSV: {mkey}={got} vs {ckey}={want}")
        # Wall-clock runtime of this export is not an audited number; drop it.
        run["metrics"].pop("execution_time_seconds", None)
        run["metrics"].pop("stage_runtimes_seconds", None)
        # Free-text explanations (e.g. PAPS rejection reasons) embed the research site
        # names; the UI must only show generic labels.
        run = _generic_names(run, raw_names)
        run["custody"] = build_recorded_custody(run)
        run["recorded"] = True
        run["scenario_number"] = sid
        runs[f"S{sid}"] = run
        print(f"  S{sid} {scen.scenario_id}: reproduced "
              f"(safe {run['metrics']['shipment_safe_delivered_kg']} kg, J {run['metrics']['jains_fairness_index']})")
    return runs


def write_json(name: str, data: Any, check: bool) -> bool:
    path = os.path.join(OUT_DIR, name)
    if name == "recorded_runs.json":  # large: compact encoding keeps the web bundle small
        text = json.dumps(data, separators=(",", ":"), ensure_ascii=False) + "\n"
    else:
        text = json.dumps(data, indent=1, sort_keys=False, ensure_ascii=False) + "\n"
    if check:
        if not os.path.exists(path):
            print(f"MISSING {path}")
            return False
        with open(path, encoding="utf-8") as fh:
            same = fh.read() == text
        print(("OK      " if same else "STALE   ") + os.path.relpath(path, ROOT))
        return same
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)
    print(f"wrote   {os.path.relpath(path, ROOT)} ({len(text) / 1024:.1f} KiB)")
    return True


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="verify lib/generated is up to date; write nothing")
    args = ap.parse_args()
    os.makedirs(OUT_DIR, exist_ok=True)

    sites = export_sites()
    phase_d = export_phase_d()
    payloads = {
        "sites.json": sites,
        "phase_d.json": phase_d,
        "phase_c.json": export_phase_c(),
        "models.json": {**export_models(), "datasets": export_datasets()},
        "paps.json": export_paps(),
        "v2.json": export_v2(),
    }
    print("Re-running Phase D scenarios 1-9 and checking against the audited CSV ...")
    payloads["recorded_runs.json"] = export_recorded_runs(phase_d)
    payloads["meta.json"] = {
        "generator": "scripts/export_frontend_data.py",
        "sources_sha256": dict(sorted(SOURCES.items())),
    }
    ok = True
    for name, data in payloads.items():
        ok = write_json(name, data, args.check) and ok
    if args.check and not ok:
        print("lib/generated is stale: run python scripts/export_frontend_data.py")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
