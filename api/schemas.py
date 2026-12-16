"""Pydantic request/response schemas. Input models mirror src/pipeline/contracts.py."""

from datetime import datetime
from typing import Any, Dict, List, Literal, Optional

from pydantic import BaseModel, ConfigDict, Field

FoodCategoryLit = Literal["Cooked_Meals", "Dairy_Paneer", "Bakery_Pastry", "Fresh_Produce", "Packaged_Pantry"]
ALL_CATEGORIES = ["Cooked_Meals", "Dairy_Paneer", "Bakery_Pastry", "Fresh_Produce", "Packaged_Pantry"]


# ----------------------------------------------------------------- auth
class LoginRequest(BaseModel):
    email: str
    password: str


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    email: str
    name: str
    role: str
    donor_id: Optional[str] = None
    ngo_id: Optional[str] = None
    vehicle_id: Optional[str] = None
    status: str = "active"
    must_change_password: bool = False


class UserAdminOut(UserOut):
    phone: Optional[str] = None
    is_active: bool = True
    review_note: Optional[str] = None
    created_at: datetime
    last_login_at: Optional[datetime] = None
    site_name: Optional[str] = None
    site_zone: Optional[str] = None


class SignupSite(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    zone: str = Field(default="", max_length=100)
    lat: float = Field(ge=-90, le=90)
    lon: float = Field(ge=-180, le=180)
    # donor kitchens
    capacity_kg: float = Field(default=200.0, gt=0, le=100000)
    # NGOs
    storage_capacity_kg: float = Field(default=200.0, gt=0, le=100000)
    daily_demand_kg: float = Field(default=60.0, ge=0, le=100000)
    people_served: Optional[int] = Field(default=None, ge=0, le=1000000)
    accepted_categories: List[str] = Field(default_factory=lambda: list(ALL_CATEGORIES))


class RegisterRequest(BaseModel):
    role: Literal["donor", "ngo"]
    name: str = Field(min_length=2, max_length=120, description="Contact person")
    email: str = Field(min_length=5, max_length=200, pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    password: str = Field(min_length=10, max_length=200)
    phone: Optional[str] = Field(default=None, max_length=40)
    site: SignupSite


class RegisterOut(BaseModel):
    status: str
    message: str


class ChangePasswordRequest(BaseModel):
    current_password: str
    new_password: str = Field(min_length=10, max_length=200)


class StaffCreate(BaseModel):
    email: str = Field(min_length=5, max_length=200, pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    name: str = Field(min_length=2, max_length=120)
    role: Literal["admin", "dispatcher", "driver", "donor", "ngo"]
    phone: Optional[str] = Field(default=None, max_length=40)
    vehicle_id: Optional[str] = None
    donor_id: Optional[str] = None
    ngo_id: Optional[str] = None


class UserUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=2, max_length=120)
    phone: Optional[str] = Field(default=None, max_length=40)
    is_active: Optional[bool] = None
    vehicle_id: Optional[str] = None


class ReviewRequest(BaseModel):
    note: Optional[str] = Field(default=None, max_length=500)


class TempPasswordOut(BaseModel):
    user: UserAdminOut
    temporary_password: str
    message: str = "Share this password with the user privately. It is shown only once; they must change it at first sign-in."


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


class DemoAccount(BaseModel):
    email: str
    name: str
    role: str
    description: str


# ----------------------------------------------------------------- contracts mirror
class DonorInputSchema(BaseModel):
    """Mirror of contracts.DonorInput."""
    donor_id: str = Field(min_length=1)
    name: str
    lat: float = Field(ge=-90, le=90)
    lon: float = Field(ge=-180, le=180)
    food_category: FoodCategoryLit
    dietary_type: str = "Any"
    quantity_kg: Optional[float] = Field(default=None, ge=0)
    preparation_time_hours_ago: float = Field(default=0.0, ge=0)
    ambient_temp_c: float = 30.0
    storage_type: str = "Insulated Container"
    reported_shelf_life_hours: Optional[float] = Field(default=None, gt=0)
    requires_cold_chain: bool = False
    minimum_drop_size_kg: float = 5.0


class NGOInputSchema(BaseModel):
    """Mirror of contracts.NGOInput."""
    ngo_id: str = Field(min_length=1)
    name: str
    lat: float = Field(ge=-90, le=90)
    lon: float = Field(ge=-180, le=180)
    daily_demand_kg: Optional[float] = Field(default=None, ge=0)
    storage_capacity_kg: float = Field(default=200.0, gt=0)
    current_inventory_kg: float = Field(default=0.0, ge=0)
    vulnerability_weight: float = Field(default=1.0, ge=1.0)
    accepted_categories: List[str] = Field(default_factory=lambda: list(ALL_CATEGORIES))
    is_verified: bool = True
    is_active: bool = True


class VehicleInputSchema(BaseModel):
    """Mirror of contracts.VehicleInput."""
    vehicle_id: str = Field(min_length=1)
    name: str
    capacity_kg: float = Field(gt=0)
    max_shift_hours: float = Field(default=8.0, gt=0)
    speed_kmh: float = 25.0


class CustomScenario(BaseModel):
    description: str = "Custom scenario submitted through the API"
    donors: List[DonorInputSchema] = Field(min_length=1)
    ngos: List[NGOInputSchema] = Field(min_length=1)
    vehicles: List[VehicleInputSchema] = Field(min_length=1)
    mandatory_safety_buffer_hours: float = Field(default=1.0, ge=0)


class RunOptions(BaseModel):
    enforce_min_drop: Optional[bool] = Field(
        default=None, description="Apply min_drop_size_kg in PAPS (default: server setting, off)")
    enforce_shift_in_insertion: Optional[bool] = Field(
        default=None, description="Reject PA-VRP insertions that exceed the driver shift (default off)")


class PipelineRunRequest(BaseModel):
    """Exactly one of scenario_id, custom or use_open_donations."""
    scenario_id: Optional[int] = Field(default=None, ge=1, le=10)
    custom: Optional[CustomScenario] = None
    use_open_donations: bool = False
    options: RunOptions = Field(default_factory=RunOptions)


class PipelineRunSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    source: str
    scenario_ref: Optional[str]
    status: str
    runtime_seconds: float
    metrics: Dict[str, Any]
    invariants: Dict[str, Any]
    options: Dict[str, Any] = {}
    error: Optional[str] = None
    created_at: datetime


class PipelineRunOut(PipelineRunSummary):
    result: Dict[str, Any]


class ScenarioOut(BaseModel):
    id: int
    scenario_id: str
    description: str
    num_donors: int
    num_ngos: int
    num_vehicles: int
    total_supply_kg: Optional[float]
    total_demand_kg: Optional[float]
    road_disruption: Optional[List[str]] = None
    expects_validation_error: bool = False


# ----------------------------------------------------------------- CRUD
class DonorBase(BaseModel):
    name: str
    zone: str = ""
    lat: float = Field(ge=-90, le=90)
    lon: float = Field(ge=-180, le=180)
    capacity_kg: float = Field(default=200.0, gt=0)
    is_active: bool = True


class DonorCreate(DonorBase):
    id: str = Field(min_length=1, max_length=40, pattern=r"^[A-Za-z0-9_\-]+$")
    code: Optional[str] = None


class DonorUpdate(BaseModel):
    name: Optional[str] = None
    zone: Optional[str] = None
    lat: Optional[float] = Field(default=None, ge=-90, le=90)
    lon: Optional[float] = Field(default=None, ge=-180, le=180)
    capacity_kg: Optional[float] = Field(default=None, gt=0)
    is_active: Optional[bool] = None


class DonorOut(DonorBase):
    model_config = ConfigDict(from_attributes=True)
    id: str
    code: str


class NGOBase(BaseModel):
    name: str
    zone: str = ""
    lat: float = Field(ge=-90, le=90)
    lon: float = Field(ge=-180, le=180)
    storage_capacity_kg: float = Field(default=200.0, gt=0)
    daily_demand_kg: float = Field(default=60.0, ge=0)
    vulnerability_weight: float = Field(default=1.0, ge=1.0)
    accepted_categories: List[str] = Field(default_factory=lambda: list(ALL_CATEGORIES))
    is_verified: bool = True
    is_active: bool = True


class NGOCreate(NGOBase):
    id: str = Field(min_length=1, max_length=40, pattern=r"^[A-Za-z0-9_\-]+$")
    code: Optional[str] = None


class NGOUpdate(BaseModel):
    name: Optional[str] = None
    zone: Optional[str] = None
    lat: Optional[float] = Field(default=None, ge=-90, le=90)
    lon: Optional[float] = Field(default=None, ge=-180, le=180)
    storage_capacity_kg: Optional[float] = Field(default=None, gt=0)
    daily_demand_kg: Optional[float] = Field(default=None, ge=0)
    vulnerability_weight: Optional[float] = Field(default=None, ge=1.0)
    accepted_categories: Optional[List[str]] = None
    is_verified: Optional[bool] = None
    is_active: Optional[bool] = None


class NGOOut(NGOBase):
    model_config = ConfigDict(from_attributes=True)
    id: str
    code: str


class VehicleCreate(BaseModel):
    id: str = Field(min_length=1, max_length=40, pattern=r"^[A-Za-z0-9_\-]+$")
    code: Optional[str] = Field(default=None, max_length=20)
    name: str = Field(min_length=1, max_length=100)
    capacity_kg: float = Field(gt=0, le=20000)
    max_shift_hours: float = Field(default=8.0, gt=0, le=24)
    is_active: bool = True


class VehicleUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=100)
    capacity_kg: Optional[float] = Field(default=None, gt=0, le=20000)
    max_shift_hours: Optional[float] = Field(default=None, gt=0, le=24)
    is_active: Optional[bool] = None


class VehicleOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    code: str
    name: str
    capacity_kg: float
    max_shift_hours: float
    is_active: bool


class DonationCreate(BaseModel):
    donor_id: Optional[str] = Field(default=None, description="Required for dispatcher/admin; donors post for their own site")
    food_category: FoodCategoryLit
    dietary_type: str = "Any"
    quantity_kg: float = Field(gt=0, le=5000)
    prepared_hours_ago: float = Field(default=0.0, ge=0, le=240)
    ambient_temp_c: float = Field(default=30.0, ge=-30, le=60)
    storage_type: str = "Insulated Container"
    reported_shelf_life_hours: Optional[float] = Field(default=None, gt=0)


class DonationUpdate(BaseModel):
    quantity_kg: Optional[float] = Field(default=None, gt=0, le=5000)
    status: Optional[Literal["OPEN", "CANCELLED", "CLOSED"]] = None


class DonationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    donor_id: str
    food_category: str
    dietary_type: str
    quantity_kg: float
    prepared_hours_ago: float
    ambient_temp_c: float
    storage_type: str
    reported_shelf_life_hours: Optional[float]
    predicted_shelf_life_hours: Optional[float]
    shelf_life_source: Optional[str]
    status: str
    run_id: Optional[int]
    created_at: datetime


class CustodyEventOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    seq: int
    event_type: str
    actor: str
    timestamp: str
    details: Dict[str, Any]
    prev_hash: str
    hash: str


class ShipmentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    code: str
    run_id: int
    request_id: str
    donation_id: Optional[int]
    donor_id: str
    ngo_id: str
    vehicle_id: Optional[str]
    food_category: str
    quantity_kg: float
    shelf_life_hours: float
    planned_pickup_min: Optional[float]
    planned_delivery_min: Optional[float]
    margin_min: Optional[float]
    status: str
    created_at: datetime


class ShipmentDetail(ShipmentOut):
    events: List[CustodyEventOut] = []
    chain_ok: bool = True
    chain_message: str = ""
    qr_payload: Optional[str] = None


class ShipmentUpdate(BaseModel):
    vehicle_id: Optional[str] = None
    status: Optional[Literal["PLANNED", "HELD_BACK", "REJECTED"]] = None


class ScanRequest(BaseModel):
    action: Literal["pickup", "deliver"]
    qr_payload: Optional[str] = Field(default=None, description="Full scanned QR text, or ...")
    token: Optional[str] = Field(default=None, description="... the token typed manually")
    note: Optional[str] = Field(default=None, max_length=500)


class ConfirmRequest(BaseModel):
    accepted: bool = True
    received_kg: Optional[float] = Field(default=None, ge=0)
    note: Optional[str] = Field(default=None, max_length=500)
    qr_payload: Optional[str] = None
    token: Optional[str] = None


class CustodyEventCreate(BaseModel):
    """Admin/dispatcher manual annotation; still hash-chained."""
    event_type: Literal["REJECTED"]
    note: str = Field(max_length=500)


class ChainVerification(BaseModel):
    shipment_code: str
    ok: bool
    first_bad_seq: Optional[int]
    message: str
    length: int
