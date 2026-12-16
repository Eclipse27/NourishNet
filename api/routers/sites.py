"""CRUD for donors, NGOs and vehicles."""

from typing import List

from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session

from api.db import get_db
from api.models import NGO, Donor, User, Vehicle
from api.schemas import (DonorCreate, DonorOut, DonorUpdate, NGOCreate, NGOOut, NGOUpdate,
                         VehicleCreate, VehicleOut, VehicleUpdate)
from api.security import get_current_user, require_roles

router = APIRouter(tags=["sites"])


def _apply(obj, patch) -> None:
    for k, v in patch.model_dump(exclude_unset=True).items():
        setattr(obj, k, v)


# ------------------------------------------------------------------ donors
@router.get("/donors", response_model=List[DonorOut])
def list_donors(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return db.query(Donor).order_by(Donor.id).all()


@router.get("/donors/{donor_id}", response_model=DonorOut)
def get_donor(donor_id: str, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    d = db.get(Donor, donor_id)
    if d is None:
        raise HTTPException(404, "Donor not found")
    return d


@router.post("/donors", response_model=DonorOut, status_code=201)
def create_donor(body: DonorCreate, db: Session = Depends(get_db), _: User = Depends(require_roles("dispatcher"))):
    if db.get(Donor, body.id):
        raise HTTPException(409, "Donor id already exists")
    d = Donor(**body.model_dump(exclude={"code"}), code=body.code or body.id)
    db.add(d)
    db.commit()
    return d


@router.patch("/donors/{donor_id}", response_model=DonorOut)
def update_donor(donor_id: str, body: DonorUpdate, db: Session = Depends(get_db),
                 user: User = Depends(get_current_user)):
    d = db.get(Donor, donor_id)
    if d is None:
        raise HTTPException(404, "Donor not found")
    if user.role not in ("admin", "dispatcher") and user.donor_id != donor_id:
        raise HTTPException(403, "You can only edit your own site")
    _apply(d, body)
    db.commit()
    return d


@router.delete("/donors/{donor_id}", status_code=204)
def delete_donor(donor_id: str, db: Session = Depends(get_db), _: User = Depends(require_roles("dispatcher"))):
    """Soft delete: marks the donor inactive so history and custody stay intact."""
    d = db.get(Donor, donor_id)
    if d is None:
        raise HTTPException(404, "Donor not found")
    d.is_active = False
    db.commit()
    return Response(status_code=204)


# ------------------------------------------------------------------ NGOs
@router.get("/ngos", response_model=List[NGOOut])
def list_ngos(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return db.query(NGO).order_by(NGO.id).all()


@router.get("/ngos/{ngo_id}", response_model=NGOOut)
def get_ngo(ngo_id: str, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    n = db.get(NGO, ngo_id)
    if n is None:
        raise HTTPException(404, "NGO not found")
    return n


@router.post("/ngos", response_model=NGOOut, status_code=201)
def create_ngo(body: NGOCreate, db: Session = Depends(get_db), _: User = Depends(require_roles("dispatcher"))):
    if db.get(NGO, body.id):
        raise HTTPException(409, "NGO id already exists")
    n = NGO(**body.model_dump(exclude={"code"}), code=body.code or body.id)
    db.add(n)
    db.commit()
    return n


@router.patch("/ngos/{ngo_id}", response_model=NGOOut)
def update_ngo(ngo_id: str, body: NGOUpdate, db: Session = Depends(get_db),
               user: User = Depends(get_current_user)):
    n = db.get(NGO, ngo_id)
    if n is None:
        raise HTTPException(404, "NGO not found")
    if user.role not in ("admin", "dispatcher") and user.ngo_id != ngo_id:
        raise HTTPException(403, "You can only edit your own organisation")
    if user.role == "ngo" and (body.vulnerability_weight is not None or body.is_verified is not None):
        raise HTTPException(403, "Priority weight and verification are set by the dispatcher")
    _apply(n, body)
    db.commit()
    return n


@router.delete("/ngos/{ngo_id}", status_code=204)
def delete_ngo(ngo_id: str, db: Session = Depends(get_db), _: User = Depends(require_roles("dispatcher"))):
    """Soft delete (inactive)."""
    n = db.get(NGO, ngo_id)
    if n is None:
        raise HTTPException(404, "NGO not found")
    n.is_active = False
    db.commit()
    return Response(status_code=204)


# ------------------------------------------------------------------ vehicles
@router.get("/vehicles", response_model=List[VehicleOut])
def list_vehicles(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return db.query(Vehicle).order_by(Vehicle.id).all()


@router.post("/vehicles", response_model=VehicleOut, status_code=201)
def create_vehicle(body: VehicleCreate, db: Session = Depends(get_db), _: User = Depends(require_roles("dispatcher"))):
    if db.get(Vehicle, body.id):
        raise HTTPException(409, "Vehicle id already exists")
    v = Vehicle(**body.model_dump(exclude={"code"}), code=body.code or body.id)
    db.add(v)
    db.commit()
    return v


@router.patch("/vehicles/{vehicle_id}", response_model=VehicleOut)
def update_vehicle(vehicle_id: str, body: VehicleUpdate, db: Session = Depends(get_db),
                   _: User = Depends(require_roles("dispatcher"))):
    v = db.get(Vehicle, vehicle_id)
    if v is None:
        raise HTTPException(404, "Vehicle not found")
    _apply(v, body)
    db.commit()
    return v
