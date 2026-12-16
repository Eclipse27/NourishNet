"""ORM models. See docs/er_diagram.md for the entity-relationship diagram."""

from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import (JSON, Boolean, DateTime, Float, ForeignKey, Integer, String, Text,
                        UniqueConstraint)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from api.db import Base

ROLES = ("admin", "dispatcher", "donor", "ngo", "driver")


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    email: Mapped[str] = mapped_column(String(200), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(200))
    role: Mapped[str] = mapped_column(String(20), index=True)
    password_hash: Mapped[str] = mapped_column(String(300))
    donor_id: Mapped[Optional[str]] = mapped_column(ForeignKey("donors.id"), nullable=True)
    ngo_id: Mapped[Optional[str]] = mapped_column(ForeignKey("ngos.id"), nullable=True)
    vehicle_id: Mapped[Optional[str]] = mapped_column(ForeignKey("vehicles.id"), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    # active | pending (self sign-up awaiting approval) | rejected
    status: Mapped[str] = mapped_column(String(20), default="active", server_default="active", index=True)
    must_change_password: Mapped[bool] = mapped_column(Boolean, default=False, server_default="0")
    phone: Mapped[Optional[str]] = mapped_column(String(40), nullable=True)
    review_note: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    last_login_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class Donor(Base):
    __tablename__ = "donors"
    id: Mapped[str] = mapped_column(String(40), primary_key=True)  # e.g. DON_03
    code: Mapped[str] = mapped_column(String(20))                   # e.g. D03
    name: Mapped[str] = mapped_column(String(200))                  # generic label
    zone: Mapped[str] = mapped_column(String(100), default="")
    lat: Mapped[float] = mapped_column(Float)
    lon: Mapped[float] = mapped_column(Float)
    capacity_kg: Mapped[float] = mapped_column(Float, default=200.0)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class NGO(Base):
    __tablename__ = "ngos"
    id: Mapped[str] = mapped_column(String(40), primary_key=True)  # e.g. REC_03
    code: Mapped[str] = mapped_column(String(20))                   # e.g. N03
    name: Mapped[str] = mapped_column(String(200))
    zone: Mapped[str] = mapped_column(String(100), default="")
    lat: Mapped[float] = mapped_column(Float)
    lon: Mapped[float] = mapped_column(Float)
    storage_capacity_kg: Mapped[float] = mapped_column(Float, default=200.0)
    daily_demand_kg: Mapped[float] = mapped_column(Float, default=60.0)
    vulnerability_weight: Mapped[float] = mapped_column(Float, default=1.0)
    accepted_categories: Mapped[list] = mapped_column(JSON, default=list)
    is_verified: Mapped[bool] = mapped_column(Boolean, default=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class Vehicle(Base):
    __tablename__ = "vehicles"
    id: Mapped[str] = mapped_column(String(40), primary_key=True)  # VEH_01
    code: Mapped[str] = mapped_column(String(20))                   # V01
    name: Mapped[str] = mapped_column(String(100))
    capacity_kg: Mapped[float] = mapped_column(Float, default=250.0)
    max_shift_hours: Mapped[float] = mapped_column(Float, default=8.0)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)


class Donation(Base):
    """A surplus lot posted by a donor kitchen."""
    __tablename__ = "donations"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    donor_id: Mapped[str] = mapped_column(ForeignKey("donors.id"), index=True)
    food_category: Mapped[str] = mapped_column(String(40))
    dietary_type: Mapped[str] = mapped_column(String(40), default="Any")
    quantity_kg: Mapped[float] = mapped_column(Float)
    prepared_hours_ago: Mapped[float] = mapped_column(Float, default=0.0)
    ambient_temp_c: Mapped[float] = mapped_column(Float, default=30.0)
    storage_type: Mapped[str] = mapped_column(String(60), default="Insulated Container")
    reported_shelf_life_hours: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    predicted_shelf_life_hours: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    shelf_life_source: Mapped[Optional[str]] = mapped_column(String(60), nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="OPEN", index=True)  # OPEN|ALLOCATED|CLOSED|CANCELLED
    run_id: Mapped[Optional[int]] = mapped_column(ForeignKey("pipeline_runs.id"), nullable=True)
    created_by: Mapped[Optional[int]] = mapped_column(ForeignKey("users.id"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    donor = relationship("Donor")


class PipelineRun(Base):
    __tablename__ = "pipeline_runs"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    source: Mapped[str] = mapped_column(String(30))          # scenario | custom | open_donations
    scenario_ref: Mapped[Optional[str]] = mapped_column(String(60), nullable=True)
    status: Mapped[str] = mapped_column(String(20))          # SUCCESS | PARTIAL | FAILED | ERROR
    runtime_seconds: Mapped[float] = mapped_column(Float, default=0.0)
    metrics: Mapped[dict] = mapped_column(JSON, default=dict)
    invariants: Mapped[dict] = mapped_column(JSON, default=dict)
    result: Mapped[dict] = mapped_column(JSON, default=dict)  # full serialized plan
    options: Mapped[dict] = mapped_column(JSON, default=dict)
    error: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_by: Mapped[Optional[int]] = mapped_column(ForeignKey("users.id"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class Shipment(Base):
    """One allocation drop (donor lot -> NGO) produced by a pipeline run."""
    __tablename__ = "shipments"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    code: Mapped[str] = mapped_column(String(40), unique=True, index=True)  # R12-S003
    run_id: Mapped[int] = mapped_column(ForeignKey("pipeline_runs.id"), index=True)
    request_id: Mapped[str] = mapped_column(String(120))
    donation_id: Mapped[Optional[int]] = mapped_column(ForeignKey("donations.id"), nullable=True)
    donor_id: Mapped[str] = mapped_column(String(40))
    ngo_id: Mapped[str] = mapped_column(String(40), index=True)
    vehicle_id: Mapped[Optional[str]] = mapped_column(String(40), nullable=True, index=True)
    food_category: Mapped[str] = mapped_column(String(40))
    quantity_kg: Mapped[float] = mapped_column(Float)
    shelf_life_hours: Mapped[float] = mapped_column(Float)
    planned_pickup_min: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    planned_delivery_min: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    margin_min: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    status: Mapped[str] = mapped_column(String(20), index=True)  # PLANNED|HELD_BACK|PICKED_UP|DELIVERED|RECEIVED|REJECTED
    qr_token: Mapped[str] = mapped_column(String(64))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    events = relationship("CustodyEvent", order_by="CustodyEvent.seq", cascade="all, delete-orphan")


class CustodyEvent(Base):
    __tablename__ = "custody_events"
    __table_args__ = (UniqueConstraint("shipment_id", "seq", name="uq_custody_seq"),)
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    shipment_id: Mapped[int] = mapped_column(ForeignKey("shipments.id"), index=True)
    seq: Mapped[int] = mapped_column(Integer)
    event_type: Mapped[str] = mapped_column(String(20))
    actor: Mapped[str] = mapped_column(String(200))
    timestamp: Mapped[str] = mapped_column(String(40))
    details: Mapped[dict] = mapped_column(JSON, default=dict)
    prev_hash: Mapped[str] = mapped_column(String(64))
    hash: Mapped[str] = mapped_column(String(64))
