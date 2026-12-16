"""
Runs the research pipeline (src/pipeline/orchestrator.py) for the API and persists
the result: one PipelineRun row, one Shipment row per allocation drop, and the first
two custody records (POSTED, ALLOCATED) for each shipment.
"""

import math
import secrets
import time
from datetime import datetime, timezone
from functools import lru_cache
from typing import Any, Dict, List, Optional, Tuple

from sqlalchemy.orm import Session

from api.config import settings
from api.custody import append_event
from api.models import NGO, CustodyEvent, Donation, Donor, PipelineRun, Shipment, User, Vehicle
from api.schemas import ALL_CATEGORIES, CustomScenario, PipelineRunRequest
from src.pipeline.contracts import (DonorInput, NGOInput, OperationalScenario, PipelineError,
                                    VehicleInput)
from src.pipeline.display import shipment_code
from src.routing.distance_matrix import DistanceMatrixManager

CIRCUITY = 1.166  # median road/haversine ratio of the OSRM matrix (src/routing/distance_matrix.py)
URBAN_SPEED_KMH = 25.0
DEPOT_ID, DEPOT_LAT, DEPOT_LON = "DEPOT_01", 12.8230, 80.0442


def _haversine_km(lat1, lon1, lat2, lon2) -> float:
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


class SiteAwareDistanceManager(DistanceMatrixManager):
    """OSRM matrix for the 17 research sites; haversine x 1.166 for any new site.

    New donors/NGOs registered through the API are not in the precomputed OSRM
    matrix. Their distances use the same circuity fallback the research code uses.
    """

    def __init__(self, coords: Dict[str, Tuple[float, float]]):
        super().__init__()
        known = set(self.dist_matrix.keys())
        ids = list(known | set(coords))
        # Lots posted through the API use ids like "DON_03#12": they share the
        # donor site's OSRM row when the site is one of the 17 research nodes.
        self._alias = {i: i.split("#", 1)[0] for i in ids if "#" in i and i.split("#", 1)[0] in known}

        def dist(a: str, b: str) -> Tuple[float, float]:
            ra, rb = self._alias.get(a, a), self._alias.get(b, b)
            if ra == rb:
                return 0.0, 0.0
            if ra in known and rb in known:
                return float(self.dist_matrix[ra][rb]), float(self.dur_matrix[ra][rb])
            d = round(_haversine_km(*coords[a], *coords[b]) * CIRCUITY, 3)
            return d, round(d / URBAN_SPEED_KMH * 60.0, 2)

        for a in ids:
            for b in ids:
                if a == b or (a in known and b in known) or a not in coords or b not in coords:
                    continue
                d, t = dist(a, b)
                self.dist_matrix.setdefault(a, {})[b] = d
                self.dur_matrix.setdefault(a, {})[b] = t
        self.new_site_ids = [i for i in ids if i not in known]


@lru_cache(maxsize=1)
def prediction_service():
    from src.pipeline.prediction_service import Stage1PredictiveIntelligenceService
    return Stage1PredictiveIntelligenceService()


def predict_shelf_life(category: str, storage: str, temp_c: float, prepared_hours_ago: float) -> float:
    """Stage 1 Arrhenius random-forest shelf-life estimate (hours)."""
    return float(prediction_service().perishability_predictor.predict_shelf_life(
        food_category=category, storage_type=storage, ambient_temp_c=temp_c,
        elapsed_hours=prepared_hours_ago))


def _scenario_from_custom(c: CustomScenario) -> OperationalScenario:
    return OperationalScenario(
        scenario_id="CUSTOM",
        description=c.description,
        donors=[DonorInput(**d.model_dump()) for d in c.donors],
        ngos=[NGOInput(**n.model_dump()) for n in c.ngos],
        vehicles=[VehicleInput(**v.model_dump()) for v in c.vehicles],
        mandatory_safety_buffer_hours=c.mandatory_safety_buffer_hours,
    )


def _scenario_from_open_donations(db: Session) -> Tuple[OperationalScenario, Dict[str, int]]:
    """Build a scenario from OPEN donations, active NGOs and active vehicles.

    The pipeline treats one donor id as one lot, so each donation gets a unique
    synthetic donor id "<donor>#<donation id>" mapped back afterwards. The router
    looks up coordinates by that id, so it is added to the node lookup too.
    """
    donations = db.query(Donation).filter(Donation.status == "OPEN").order_by(Donation.id).all()
    if not donations:
        raise PipelineError("No open donations to allocate. Post surplus first.")
    ngos = db.query(NGO).filter(NGO.is_active.is_(True)).all()
    vehicles = db.query(Vehicle).filter(Vehicle.is_active.is_(True)).all()
    if not ngos or not vehicles:
        raise PipelineError("Need at least one active NGO and one active vehicle.")
    donor_inputs, lot_map = [], {}
    for d in donations:
        donor: Donor = d.donor
        lot_id = f"{donor.id}#{d.id}"
        lot_map[lot_id] = d.id
        donor_inputs.append(DonorInput(
            donor_id=lot_id, name=donor.name, lat=donor.lat, lon=donor.lon,
            food_category=d.food_category, dietary_type=d.dietary_type, quantity_kg=d.quantity_kg,
            preparation_time_hours_ago=d.prepared_hours_ago, ambient_temp_c=d.ambient_temp_c,
            storage_type=d.storage_type, reported_shelf_life_hours=d.reported_shelf_life_hours))
    ngo_inputs = [NGOInput(
        ngo_id=n.id, name=n.name, lat=n.lat, lon=n.lon, daily_demand_kg=n.daily_demand_kg,
        storage_capacity_kg=n.storage_capacity_kg, vulnerability_weight=n.vulnerability_weight,
        accepted_categories=list(n.accepted_categories or ALL_CATEGORIES), is_verified=n.is_verified,
        is_active=n.is_active) for n in ngos]
    veh_inputs = [VehicleInput(vehicle_id=v.id, name=v.name, capacity_kg=v.capacity_kg,
                               max_shift_hours=v.max_shift_hours) for v in vehicles]
    scen = OperationalScenario(
        scenario_id="LIVE_OPEN_DONATIONS",
        description=f"Live cycle: {len(donations)} open donations, {len(ngo_inputs)} NGOs, {len(veh_inputs)} vehicles",
        donors=donor_inputs, ngos=ngo_inputs, vehicles=veh_inputs)
    return scen, lot_map


def _apply_names(payload: Dict[str, Any], scen: OperationalScenario) -> None:
    """For sites outside the research table, show the name stored with the site."""
    names = {d.donor_id: d.name for d in scen.donors}
    names.update({n.ngo_id: n.name for n in scen.ngos})
    base = lambda i: i.split("#", 1)[0]
    def fix(obj: Dict[str, Any], id_key: str, label_key: str) -> None:
        i = obj.get(id_key)
        if i and obj.get(label_key) == base(i) and i in names:
            obj[label_key] = names[i]
    for l in payload["lots"]:
        fix(l, "donor_id", "label")
    for n in payload["ngos"]:
        fix(n, "ngo_id", "label")
    for s in payload["shipments"]:
        fix(s, "donor_id", "donor_label")
        fix(s, "ngo_id", "ngo_label")
    for a in payload["allocations"] + payload["rejections"]:
        fix(a, "ngo_id", "ngo_label")
    for r in payload["routes"]:
        for st in r["stops"]:
            fix(st, "node_id", "label")


def _base_site(node_id: str) -> str:
    return node_id.split("#", 1)[0]


def execute(db: Session, req: PipelineRunRequest, user: Optional[User]) -> PipelineRun:
    """Validate the request, run the pipeline synchronously, persist everything."""
    from src.pipeline.orchestrator import NourishNetIntegratedPipeline
    from src.pipeline.scenarios import get_scenario
    from src.pipeline.serialization import serialize_pipeline_result
    from src.routing.interface import load_node_lookup

    chosen = [req.scenario_id is not None, req.custom is not None, req.use_open_donations]
    if sum(chosen) != 1:
        raise ValueError("Provide exactly one of scenario_id, custom, use_open_donations")

    enforce_min_drop = settings.enforce_min_drop if req.options.enforce_min_drop is None else req.options.enforce_min_drop
    enforce_shift = (settings.enforce_shift_in_insertion if req.options.enforce_shift_in_insertion is None
                     else req.options.enforce_shift_in_insertion)
    options = {"enforce_min_drop": enforce_min_drop, "enforce_shift_in_insertion": enforce_shift}

    lot_map: Dict[str, int] = {}
    if req.scenario_id is not None:
        source, ref = "scenario", f"S{req.scenario_id}"
        scen = get_scenario(req.scenario_id)
    elif req.custom is not None:
        source, ref = "custom", "CUSTOM"
        scen = _scenario_from_custom(req.custom)
    else:
        source, ref = "open_donations", "LIVE"
        scen, lot_map = _scenario_from_open_donations(db)

    node_lookup = load_node_lookup()
    coords: Dict[str, Tuple[float, float]] = {k: (v["lat"], v["lon"]) for k, v in node_lookup.items()}
    for d in scen.donors:
        coords[d.donor_id] = (d.lat, d.lon)
        node_lookup.setdefault(d.donor_id, {"name": d.name, "lat": d.lat, "lon": d.lon})
    for n in scen.ngos:
        coords[n.ngo_id] = (n.lat, n.lon)
        node_lookup.setdefault(n.ngo_id, {"name": n.name, "lat": n.lat, "lon": n.lon})

    t0 = time.perf_counter()
    run = PipelineRun(source=source, scenario_ref=ref, status="ERROR", options=options,
                      created_by=user.id if user else None)
    try:
        dm = SiteAwareDistanceManager(coords)
        pipe = NourishNetIntegratedPipeline(
            prediction_service=prediction_service(), distance_manager=dm,
            enforce_min_drop_size=enforce_min_drop, enforce_shift_limit_in_insertion=enforce_shift,
            node_lookup=node_lookup)
        result = pipe.run(scen)
        payload = serialize_pipeline_result(result, scen)
        _apply_names(payload, scen)
    except PipelineError as exc:  # includes SchemaValidationError (e.g. scenario 10)
        run.runtime_seconds = round(time.perf_counter() - t0, 4)
        run.error = str(exc)
        run.result = {"error": str(exc), "error_type": type(exc).__name__}
        db.add(run)
        db.commit()
        return run

    run.runtime_seconds = round(time.perf_counter() - t0, 4)
    run.status = result.status
    run.metrics = payload["metrics"]
    run.invariants = payload["invariants"]
    run.result = payload
    db.add(run)
    db.flush()

    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    actor = user.email if user else "system"
    for s in payload["shipments"]:
        donation_id = lot_map.get(s["donor_id"])
        sh = Shipment(
            code=f"R{run.id}-{shipment_code(s['request_id'])}", run_id=run.id, request_id=s["request_id"],
            donation_id=donation_id, donor_id=_base_site(s["donor_id"]), ngo_id=s["ngo_id"],
            vehicle_id=s["vehicle_id"], food_category=s["food_category"], quantity_kg=s["quantity_kg"],
            shelf_life_hours=s["shelf_life_hours"], planned_pickup_min=s["pickup_min"],
            planned_delivery_min=s["delivery_min"], margin_min=s["margin_min"],
            status="HELD_BACK" if s["status"] == "HELD_BACK" else "PLANNED",
            qr_token=secrets.token_urlsafe(12))
        db.add(sh)
        db.flush()
        chain: List[Dict[str, Any]] = []
        for etype, who, details in (
            ("POSTED", _base_site(s["donor_id"]), {"kg": s["quantity_kg"], "category": s["food_category"],
                                                    "shelf_life_hours": s["shelf_life_hours"],
                                                    "donation_id": donation_id}),
            ("ALLOCATED", actor, {"ngo": s["ngo_id"], "kg": s["quantity_kg"], "run_id": run.id,
                                  "vehicle": s["vehicle_id"], "planned_status": s["status"]}),
        ):
            rec = append_event(chain, sh.code, etype, who, now, details)
            chain.append(rec)
            db.add(CustodyEvent(shipment_id=sh.id, **{k: rec[k] for k in (
                "seq", "event_type", "actor", "timestamp", "details", "prev_hash", "hash")}))

    if lot_map:
        for did in lot_map.values():
            d = db.get(Donation, did)
            if d:
                d.status = "ALLOCATED"
                d.run_id = run.id
    db.commit()
    return run


def record_custody(db: Session, sh: Shipment, event_type: str, actor: str,
                   details: Optional[Dict[str, Any]] = None) -> CustodyEvent:
    chain = chain_records(sh)
    rec = append_event(chain, sh.code, event_type, actor,
                       datetime.now(timezone.utc).isoformat(timespec="seconds"), details)
    ev = CustodyEvent(shipment_id=sh.id, **{k: rec[k] for k in (
        "seq", "event_type", "actor", "timestamp", "details", "prev_hash", "hash")})
    db.add(ev)
    return ev


def chain_records(sh: Shipment) -> List[Dict[str, Any]]:
    return [{"shipment_code": sh.code, "seq": e.seq, "event_type": e.event_type, "actor": e.actor,
             "timestamp": e.timestamp, "details": e.details, "prev_hash": e.prev_hash, "hash": e.hash}
            for e in sh.events]
