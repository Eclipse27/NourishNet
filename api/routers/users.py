"""User administration: approve sign-ups (dispatcher/admin), manage staff (admin)."""

import secrets
import string
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from api.db import get_db
from api.models import NGO, Donor, User, Vehicle
from api.schemas import ReviewRequest, StaffCreate, TempPasswordOut, UserAdminOut, UserUpdate
from api.security import hash_password, require_roles

router = APIRouter(prefix="/users", tags=["users"])


def _temp_password() -> str:
    alphabet = string.ascii_letters + string.digits
    while True:
        pw = "".join(secrets.choice(alphabet) for _ in range(14))
        if any(c.isdigit() for c in pw) and any(c.isalpha() for c in pw):
            return pw


def _out(db: Session, u: User) -> UserAdminOut:
    o = UserAdminOut.model_validate(u)
    site = db.get(Donor, u.donor_id) if u.donor_id else db.get(NGO, u.ngo_id) if u.ngo_id else None
    if site is not None:
        o.site_name, o.site_zone = site.name, site.zone
    return o


def _get(db: Session, user_id: int) -> User:
    u = db.get(User, user_id)
    if u is None:
        raise HTTPException(404, "User not found")
    return u


@router.get("", response_model=List[UserAdminOut])
def list_users(status: Optional[str] = Query(None), role: Optional[str] = Query(None),
               db: Session = Depends(get_db), _: User = Depends(require_roles("dispatcher"))):
    q = db.query(User)
    if status:
        q = q.filter(User.status == status)
    if role:
        q = q.filter(User.role == role)
    return [_out(db, u) for u in q.order_by(User.status != "pending", User.created_at.desc()).all()]


@router.post("/{user_id}/approve", response_model=UserAdminOut)
def approve(user_id: int, body: ReviewRequest = ReviewRequest(), db: Session = Depends(get_db),
            reviewer: User = Depends(require_roles("dispatcher"))):
    u = _get(db, user_id)
    if u.status != "pending":
        raise HTTPException(409, f"User is {u.status}, not pending")
    u.status, u.review_note, u.is_active = "active", body.note, True
    if u.donor_id and (d := db.get(Donor, u.donor_id)):
        d.is_active = True
    if u.ngo_id and (n := db.get(NGO, u.ngo_id)):
        n.is_active, n.is_verified = True, True
    db.commit()
    return _out(db, u)


@router.post("/{user_id}/reject", response_model=UserAdminOut)
def reject(user_id: int, body: ReviewRequest = ReviewRequest(), db: Session = Depends(get_db),
           reviewer: User = Depends(require_roles("dispatcher"))):
    u = _get(db, user_id)
    if u.status != "pending":
        raise HTTPException(409, f"User is {u.status}, not pending")
    u.status, u.review_note, u.is_active = "rejected", body.note, False
    db.commit()
    return _out(db, u)


@router.post("", response_model=TempPasswordOut, status_code=201)
def create_user(body: StaffCreate, db: Session = Depends(get_db), _: User = Depends(require_roles())):
    """Admin only. Creates an active account with a one-time temporary password."""
    email = body.email.strip().lower()
    if db.query(User).filter(User.email == email).first():
        raise HTTPException(409, "An account with this email already exists")
    if body.role == "driver" and (not body.vehicle_id or db.get(Vehicle, body.vehicle_id) is None):
        raise HTTPException(422, "Drivers need an existing vehicle_id")
    if body.role == "donor" and (not body.donor_id or db.get(Donor, body.donor_id) is None):
        raise HTTPException(422, "Donor accounts need an existing donor_id")
    if body.role == "ngo" and (not body.ngo_id or db.get(NGO, body.ngo_id) is None):
        raise HTTPException(422, "NGO accounts need an existing ngo_id")
    pw = _temp_password()
    u = User(email=email, name=body.name.strip(), role=body.role, phone=body.phone, password_hash=hash_password(pw),
             status="active", must_change_password=True,
             vehicle_id=body.vehicle_id if body.role == "driver" else None,
             donor_id=body.donor_id if body.role == "donor" else None,
             ngo_id=body.ngo_id if body.role == "ngo" else None)
    db.add(u)
    db.commit()
    return TempPasswordOut(user=_out(db, u), temporary_password=pw)


@router.patch("/{user_id}", response_model=UserAdminOut)
def update_user(user_id: int, body: UserUpdate, db: Session = Depends(get_db), admin: User = Depends(require_roles())):
    u = _get(db, user_id)
    if u.id == admin.id and body.is_active is False:
        raise HTTPException(409, "You cannot deactivate your own account")
    if body.vehicle_id is not None and u.role == "driver" and db.get(Vehicle, body.vehicle_id) is None:
        raise HTTPException(422, "Unknown vehicle_id")
    for k, v in body.model_dump(exclude_unset=True).items():
        if k == "vehicle_id" and u.role != "driver":
            continue
        setattr(u, k, v)
    db.commit()
    return _out(db, u)


@router.post("/{user_id}/reset-password", response_model=TempPasswordOut)
def reset_password(user_id: int, db: Session = Depends(get_db), _: User = Depends(require_roles())):
    u = _get(db, user_id)
    pw = _temp_password()
    u.password_hash, u.must_change_password = hash_password(pw), True
    db.commit()
    return TempPasswordOut(user=_out(db, u), temporary_password=pw)
