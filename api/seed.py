"""
Seed the database with the 17-site research network (generic labels), a 4-van fleet,
demo accounts for every role, and the scenario 1 donor lots as OPEN donations.

Run:  python -m api.seed            (idempotent; skips rows that exist)
      python -m api.seed --reset    (drop and recreate all tables first; dev only)

Demo accounts (password from DEMO_PASSWORD, default "demo1234"):
  admin@demo.nourishnet.local       admin
  dispatch@demo.nourishnet.local    dispatcher
  donor.d03@demo.nourishnet.local   donor  (site D03)
  ngo.n03@demo.nourishnet.local     ngo    (site N03)
  driver.v04@demo.nourishnet.local  driver (van V04)
No real person or organisation is represented.
"""

import argparse
import csv
import os

from sqlalchemy.orm import Session

from api.config import REPO_ROOT, settings
from api.db import Base, SessionLocal, engine
from api.models import NGO, Donation, Donor, User, Vehicle
from api.schemas import ALL_CATEGORIES
from api.security import hash_password
from src.pipeline.display import site_code, site_label

NODES_CSV = os.path.join(REPO_ROOT, "data", "processed", "chennai_rescue_nodes_clean.csv")

DEMO_USERS = [
    ("admin@demo.nourishnet.local", "Demo administrator", "admin", None, None, None,
     "Full access to every screen and endpoint"),
    ("dispatch@demo.nourishnet.local", "Demo dispatcher", "dispatcher", None, None, None,
     "Plans allocation and routes for the day"),
    ("donor.d03@demo.nourishnet.local", "Demo donor kitchen (D03)", "donor", "DON_03", None, None,
     "Posts surplus food and tracks pickups"),
    ("ngo.n03@demo.nourishnet.local", "Demo partner NGO (N03)", "ngo", None, "REC_03", None,
     "Sees incoming food and confirms receipt"),
    ("driver.v04@demo.nourishnet.local", "Demo driver (V04)", "driver", None, None, "VEH_04",
     "Follows the route and scans hand-offs"),
]

# Scenario 1 NGO demand values (src/pipeline/scenarios.py) used as default daily demand.
S1_DEMAND = {"REC_01": 75.0, "REC_02": 65.0, "REC_03": 110.0, "REC_04": 55.0, "REC_05": 90.0, "REC_07": 60.0}


def seed(db: Session, network: bool = None, demo_accounts: bool = None) -> dict:
    """Idempotent. network: 17-site pilot network + 4 vans. demo_accounts: the five
    demo logins and scenario-1 lots (off by default when APP_ENV=production).
    Also creates the first administrator from ADMIN_EMAIL / ADMIN_PASSWORD."""
    network = settings.seed_network if network is None else network
    demo_accounts = settings.seed_demo_accounts if demo_accounts is None else demo_accounts
    created = {"donors": 0, "ngos": 0, "vehicles": 0, "users": 0, "donations": 0, "admin": 0}
    if settings.admin_email and settings.admin_password:
        if db.query(User).filter(User.email == settings.admin_email).first() is None:
            db.add(User(email=settings.admin_email, name=settings.admin_name, role="admin",
                        password_hash=hash_password(settings.admin_password), status="active"))
            created["admin"] = 1
            db.flush()
    if not network:
        db.commit()
        return created
    with open(NODES_CSV, newline="", encoding="utf-8") as fh:
        nodes = list(csv.DictReader(fh))
    for n in nodes:
        nid, kind = n["node_id"], n["node_type"]
        if kind == "donor" and db.get(Donor, nid) is None:
            db.add(Donor(id=nid, code=site_code(nid), name=site_label(nid), zone=n["zone"],
                         lat=float(n["lat"]), lon=float(n["lon"]), capacity_kg=float(n["capacity_kg"])))
            created["donors"] += 1
        elif kind == "recipient" and db.get(NGO, nid) is None:
            db.add(NGO(id=nid, code=site_code(nid), name=site_label(nid), zone=n["zone"],
                       lat=float(n["lat"]), lon=float(n["lon"]), storage_capacity_kg=float(n["capacity_kg"]),
                       vulnerability_weight=float(n["priority_weight"]),
                       daily_demand_kg=S1_DEMAND.get(nid, 60.0), accepted_categories=list(ALL_CATEGORIES)))
            created["ngos"] += 1
    for i in range(1, 5):
        vid = f"VEH_{i:02d}"
        if db.get(Vehicle, vid) is None:
            db.add(Vehicle(id=vid, code=f"V{i:02d}", name=f"Van {i:02d}", capacity_kg=250.0, max_shift_hours=8.0))
            created["vehicles"] += 1
    db.flush()
    if not demo_accounts:
        db.commit()
        return created
    for email, name, role, donor_id, ngo_id, vehicle_id, _ in DEMO_USERS:
        if db.query(User).filter(User.email == email).first() is None:
            db.add(User(email=email, name=name, role=role, password_hash=hash_password(settings.demo_password),
                        donor_id=donor_id, ngo_id=ngo_id, vehicle_id=vehicle_id))
            created["users"] += 1
    if db.query(Donation).count() == 0:
        from api.services.pipeline_service import predict_shelf_life
        from src.pipeline.scenarios import get_scenario
        for d in get_scenario(1).donors:
            rsl = round(predict_shelf_life(d.food_category, d.storage_type, d.ambient_temp_c,
                                           d.preparation_time_hours_ago), 2)
            db.add(Donation(predicted_shelf_life_hours=rsl, shelf_life_source="ML_PERISHABILITY_ARRHENIUS",donor_id=d.donor_id, food_category=d.food_category, dietary_type=d.dietary_type,
                            quantity_kg=d.quantity_kg, prepared_hours_ago=d.preparation_time_hours_ago,
                            ambient_temp_c=d.ambient_temp_c, storage_type=d.storage_type, status="OPEN"))
            created["donations"] += 1
    db.commit()
    return created


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--reset", action="store_true", help="drop and recreate all tables (dev only)")
    args = ap.parse_args()
    if args.reset:
        Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    with SessionLocal() as db:
        print("seeded:", seed(db))


if __name__ == "__main__":
    main()
