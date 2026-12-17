"""Shipments (created by pipeline runs), QR hand-off scans and the custody chain."""

import hmac
import io
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Response
from sqlalchemy.orm import Session

from api.custody import verify_chain
from api.db import get_db
from api.models import PipelineRun, Shipment, User
from api.schemas import (ChainVerification, ConfirmRequest, CustodyEventCreate, CustodyEventOut,
                         ScanRequest, ShipmentDetail, ShipmentOut, ShipmentUpdate)
from api.security import get_current_user, require_roles
from api.services.pipeline_service import chain_records, record_custody

router = APIRouter(prefix="/shipments", tags=["shipments"])
QR_PREFIX = "NNSHIP"


def qr_payload(sh: Shipment) -> str:
    return f"{QR_PREFIX}:{sh.code}:{sh.qr_token}"


def _get(db: Session, code: str) -> Shipment:
    sh = db.query(Shipment).filter(Shipment.code == code).first()
    if sh is None:
        raise HTTPException(404, "Shipment not found")
    return sh


def _visible(sh: Shipment, user: User) -> bool:
    if user.role in ("admin", "dispatcher"):
        return True
    if user.role == "driver":
        return sh.vehicle_id == user.vehicle_id
    if user.role == "ngo":
        return sh.ngo_id == user.ngo_id
    if user.role == "donor":
        return sh.donor_id == user.donor_id
    return False


def _check_token(sh: Shipment, payload: Optional[str], token: Optional[str]) -> None:
    if payload:
        parts = payload.strip().split(":")
        if len(parts) != 3 or parts[0] != QR_PREFIX:
            raise HTTPException(400, "Not a NourishNet shipment code")
        if parts[1] != sh.code:
            raise HTTPException(409, f"Scanned code is for {parts[1]}, not {sh.code}")
        token = parts[2]
    if not token or not hmac.compare_digest(token.strip().encode(), sh.qr_token.encode()):
        raise HTTPException(403, "Hand-off code does not match this shipment")


def _detail(sh: Shipment, user: User) -> ShipmentDetail:
    ok, _, msg = verify_chain(chain_records(sh))
    d = ShipmentDetail.model_validate(sh)
    d.events = [CustodyEventOut.model_validate(e) for e in sh.events]
    d.chain_ok, d.chain_message = ok, msg
    if user.role in ("admin", "dispatcher") or (user.role == "donor" and sh.donor_id == user.donor_id):
        d.qr_payload = qr_payload(sh)  # printed and attached at the donor kitchen
    return d


@router.get("", response_model=List[ShipmentOut])
def list_shipments(run_id: Optional[int] = Query(None, description="default: latest successful run"),
                   status: Optional[str] = None, db: Session = Depends(get_db),
                   user: User = Depends(get_current_user)):
    if run_id is None:
        last = db.query(PipelineRun).filter(PipelineRun.status != "ERROR").order_by(PipelineRun.id.desc()).first()
        if last is None:
            return []
        run_id = last.id
    q = db.query(Shipment).filter(Shipment.run_id == run_id)
    if user.role == "driver":
        q = q.filter(Shipment.vehicle_id == user.vehicle_id)
    elif user.role == "ngo":
        q = q.filter(Shipment.ngo_id == user.ngo_id)
    elif user.role == "donor":
        q = q.filter(Shipment.donor_id == user.donor_id)
    if status:
        q = q.filter(Shipment.status == status.upper())
    return q.order_by(Shipment.planned_pickup_min.is_(None), Shipment.planned_pickup_min, Shipment.id).all()


@router.get("/{code}", response_model=ShipmentDetail)
def get_shipment(code: str, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    sh = _get(db, code)
    if not _visible(sh, user):
        raise HTTPException(404, "Shipment not found")
    return _detail(sh, user)


@router.patch("/{code}", response_model=ShipmentDetail)
def update_shipment(code: str, body: ShipmentUpdate, db: Session = Depends(get_db),
                    user: User = Depends(require_roles("dispatcher"))):
    sh = _get(db, code)
    if sh.status not in ("PLANNED", "HELD_BACK"):
        raise HTTPException(409, f"Shipment already {sh.status}; it can no longer be edited")
    for k, v in body.model_dump(exclude_unset=True).items():
        setattr(sh, k, v)
    db.commit()
    return _detail(sh, user)


@router.delete("/{code}", status_code=204)
def delete_shipment(code: str, db: Session = Depends(get_db), user: User = Depends(require_roles("admin"))):
    """Admin only, and only before any hand-off was scanned."""
    sh = _get(db, code)
    if any(e.event_type in ("PICKED_UP", "DELIVERED", "RECEIVED") for e in sh.events):
        raise HTTPException(409, "Shipment has hand-offs in its custody chain and cannot be deleted")
    db.delete(sh)
    db.commit()
    return Response(status_code=204)


@router.get("/{code}/qr.png")
def shipment_qr(code: str, db: Session = Depends(get_db),
                user: User = Depends(require_roles("dispatcher", "donor"))):
    import qrcode
    sh = _get(db, code)
    if user.role == "donor" and sh.donor_id != user.donor_id:
        raise HTTPException(404, "Shipment not found")
    img = qrcode.make(qr_payload(sh), box_size=8, border=2)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return Response(buf.getvalue(), media_type="image/png")


@router.post("/{code}/scan", response_model=ShipmentDetail)
def scan(code: str, body: ScanRequest, db: Session = Depends(get_db),
         user: User = Depends(require_roles("driver", "dispatcher"))):
    sh = _get(db, code)
    if user.role == "driver" and sh.vehicle_id != user.vehicle_id:
        raise HTTPException(403, "This shipment is not assigned to your vehicle")
    _check_token(sh, body.qr_payload, body.token)
    if body.action == "pickup":
        if sh.status != "PLANNED":
            raise HTTPException(409, f"Cannot pick up a shipment that is {sh.status}")
        sh.status, etype = "PICKED_UP", "PICKED_UP"
    else:
        if sh.status != "PICKED_UP":
            raise HTTPException(409, f"Cannot deliver a shipment that is {sh.status}")
        sh.status, etype = "DELIVERED", "DELIVERED"
    record_custody(db, sh, etype, user.email, {"kg": sh.quantity_kg, "vehicle": sh.vehicle_id,
                                                "method": "qr" if body.qr_payload else "manual",
                                                "note": body.note})
    db.commit()
    db.refresh(sh)
    return _detail(sh, user)


@router.post("/{code}/confirm", response_model=ShipmentDetail)
def confirm_receipt(code: str, body: ConfirmRequest, db: Session = Depends(get_db),
                    user: User = Depends(require_roles("ngo", "dispatcher"))):
    sh = _get(db, code)
    if user.role == "ngo" and sh.ngo_id != user.ngo_id:
        raise HTTPException(403, "This shipment is not addressed to your organisation")
    if sh.status != "DELIVERED":
        raise HTTPException(409, f"Can only confirm a DELIVERED shipment (status {sh.status})")
    if body.qr_payload or body.token:
        _check_token(sh, body.qr_payload, body.token)
    sh.status = "RECEIVED" if body.accepted else "REJECTED"
    record_custody(db, sh, "RECEIVED" if body.accepted else "REJECTED", user.email, {
        "received_kg": body.received_kg if body.received_kg is not None else (sh.quantity_kg if body.accepted else 0),
        "note": body.note})
    db.commit()
    db.refresh(sh)
    return _detail(sh, user)


@router.get("/{code}/custody", response_model=List[CustodyEventOut])
def custody(code: str, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    sh = _get(db, code)
    if not _visible(sh, user):
        raise HTTPException(404, "Shipment not found")
    return sh.events


@router.post("/{code}/custody", response_model=CustodyEventOut, status_code=201)
def add_custody_event(code: str, body: CustodyEventCreate, db: Session = Depends(get_db),
                      user: User = Depends(require_roles("dispatcher"))):
    """Dispatcher annotation (e.g. food rejected at the dock). Appended to the chain."""
    sh = _get(db, code)
    ev = record_custody(db, sh, body.event_type, user.email, {"note": body.note})
    if body.event_type == "REJECTED":
        sh.status = "REJECTED"
    db.commit()
    return ev


@router.get("/{code}/verify", response_model=ChainVerification)
def verify(code: str, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    sh = _get(db, code)
    if not _visible(sh, user):
        raise HTTPException(404, "Shipment not found")
    recs = chain_records(sh)
    ok, bad, msg = verify_chain(recs)
    return ChainVerification(shipment_code=sh.code, ok=ok, first_bad_seq=bad, message=msg, length=len(recs))
