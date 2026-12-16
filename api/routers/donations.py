"""Donor surplus posts. Posting runs the Stage 1 shelf-life model immediately."""

from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Response
from sqlalchemy.orm import Session

from api.db import get_db
from api.models import Donation, Donor, User
from api.schemas import DonationCreate, DonationOut, DonationUpdate
from api.security import get_current_user, require_roles
from api.services.pipeline_service import predict_shelf_life

router = APIRouter(prefix="/donations", tags=["donations"])


@router.get("", response_model=List[DonationOut])
def list_donations(status: Optional[str] = Query(None), donor_id: Optional[str] = Query(None),
                   db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    q = db.query(Donation)
    if user.role == "donor":
        q = q.filter(Donation.donor_id == user.donor_id)
    elif donor_id:
        q = q.filter(Donation.donor_id == donor_id)
    if status:
        q = q.filter(Donation.status == status.upper())
    return q.order_by(Donation.id.desc()).all()


@router.post("", response_model=DonationOut, status_code=201)
def create_donation(body: DonationCreate, db: Session = Depends(get_db),
                    user: User = Depends(require_roles("donor", "dispatcher"))):
    donor_id = user.donor_id if user.role == "donor" else body.donor_id
    if not donor_id:
        raise HTTPException(422, "donor_id is required")
    if user.role == "donor" and body.donor_id and body.donor_id != user.donor_id:
        raise HTTPException(403, "Donors can only post for their own site")
    donor = db.get(Donor, donor_id)
    if donor is None or not donor.is_active:
        raise HTTPException(404, "Donor not found or inactive")
    rsl = round(predict_shelf_life(body.food_category, body.storage_type, body.ambient_temp_c,
                                   body.prepared_hours_ago), 2)
    d = Donation(**body.model_dump(exclude={"donor_id"}), donor_id=donor_id,
                 predicted_shelf_life_hours=rsl,
                 shelf_life_source="REPORTED_OPERATIONAL_INPUT" if body.reported_shelf_life_hours
                 else "ML_PERISHABILITY_ARRHENIUS",
                 created_by=user.id)
    db.add(d)
    db.commit()
    return d


@router.get("/{donation_id}", response_model=DonationOut)
def get_donation(donation_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    d = db.get(Donation, donation_id)
    if d is None or (user.role == "donor" and d.donor_id != user.donor_id):
        raise HTTPException(404, "Donation not found")
    return d


@router.patch("/{donation_id}", response_model=DonationOut)
def update_donation(donation_id: int, body: DonationUpdate, db: Session = Depends(get_db),
                    user: User = Depends(require_roles("donor", "dispatcher"))):
    d = db.get(Donation, donation_id)
    if d is None or (user.role == "donor" and d.donor_id != user.donor_id):
        raise HTTPException(404, "Donation not found")
    if d.status != "OPEN":
        raise HTTPException(409, f"Donation is {d.status}; only OPEN donations can change")
    for k, v in body.model_dump(exclude_unset=True).items():
        setattr(d, k, v)
    db.commit()
    return d


@router.delete("/{donation_id}", status_code=204)
def cancel_donation(donation_id: int, db: Session = Depends(get_db),
                    user: User = Depends(require_roles("donor", "dispatcher"))):
    d = db.get(Donation, donation_id)
    if d is None or (user.role == "donor" and d.donor_id != user.donor_id):
        raise HTTPException(404, "Donation not found")
    if d.status != "OPEN":
        raise HTTPException(409, "Only OPEN donations can be cancelled")
    d.status = "CANCELLED"
    db.commit()
    return Response(status_code=204)
