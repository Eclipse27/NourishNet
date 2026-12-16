import secrets
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from api import ratelimit
from api.config import settings
from api.db import get_db
from api.models import NGO, Donor, User
from api.schemas import (ChangePasswordRequest, DemoAccount, LoginRequest, RegisterOut, RegisterRequest,
                         TokenOut, UserOut)
from api.security import (create_token, get_current_user, hash_password, password_problems,
                          verify_password)

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=TokenOut)
def login(body: LoginRequest, request: Request, db: Session = Depends(get_db)):
    email = body.email.strip().lower()
    ratelimit.check(f"login-ip:{ratelimit.client_ip(request)}", limit=30, window_seconds=900)
    ratelimit.check(f"login-email:{email}", limit=10, window_seconds=900)
    user = db.query(User).filter(User.email == email).first()
    if user is None or not verify_password(body.password, user.password_hash):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Incorrect email or password")
    if user.status == "pending":
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Your account is waiting for approval by a NourishNet dispatcher.")
    if user.status == "rejected":
        raise HTTPException(status.HTTP_403_FORBIDDEN, "This registration was not approved." +
                            (f" Note: {user.review_note}" if user.review_note else ""))
    if not user.is_active:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "This account has been deactivated.")
    user.last_login_at = datetime.now(timezone.utc)
    db.commit()
    return TokenOut(access_token=create_token(user), user=UserOut.model_validate(user))


@router.get("/me", response_model=UserOut)
def me(user: User = Depends(get_current_user)):
    return user


@router.post("/register", response_model=RegisterOut, status_code=201)
def register(body: RegisterRequest, request: Request, db: Session = Depends(get_db)):
    """Self sign-up for donor kitchens and NGOs. The account and its site stay
    inactive until a dispatcher approves them."""
    if not settings.allow_self_signup:
        raise HTTPException(403, "Self sign-up is disabled. Contact the NourishNet team.")
    ratelimit.check(f"register-ip:{ratelimit.client_ip(request)}", limit=5, window_seconds=3600)
    email = body.email.strip().lower()
    problems = password_problems(body.password, email)
    if problems:
        raise HTTPException(422, "Password needs " + ", ".join(problems) + ".")
    if db.query(User).filter(User.email == email).first():
        raise HTTPException(409, "An account with this email already exists.")
    site_suffix = secrets.token_hex(3).upper()
    if body.role == "donor":
        site = Donor(id=f"DON_{site_suffix}", code=f"D-{site_suffix}", name=body.site.name.strip(),
                     zone=body.site.zone.strip(), lat=body.site.lat, lon=body.site.lon,
                     capacity_kg=body.site.capacity_kg, is_active=False)
    else:
        site = NGO(id=f"REC_{site_suffix}", code=f"N-{site_suffix}", name=body.site.name.strip(),
                   zone=body.site.zone.strip(), lat=body.site.lat, lon=body.site.lon,
                   storage_capacity_kg=body.site.storage_capacity_kg, daily_demand_kg=body.site.daily_demand_kg,
                   vulnerability_weight=1.0, accepted_categories=list(body.site.accepted_categories),
                   is_verified=False, is_active=False)
    db.add(site)
    db.flush()
    db.add(User(email=email, name=body.name.strip(), role=body.role, phone=body.phone,
                password_hash=hash_password(body.password), status="pending",
                donor_id=site.id if body.role == "donor" else None,
                ngo_id=site.id if body.role == "ngo" else None))
    db.commit()
    return RegisterOut(status="pending", message="Thanks! Your registration is waiting for approval. "
                                                 "You can sign in once a dispatcher has verified it.")


@router.post("/change-password", response_model=TokenOut)
def change_password(body: ChangePasswordRequest, request: Request, db: Session = Depends(get_db),
                    user: User = Depends(get_current_user)):
    ratelimit.check(f"chpw:{user.id}", limit=10, window_seconds=900)
    if not verify_password(body.current_password, user.password_hash):
        raise HTTPException(400, "Current password is incorrect.")
    problems = password_problems(body.new_password, user.email)
    if problems:
        raise HTTPException(422, "Password needs " + ", ".join(problems) + ".")
    if body.new_password == body.current_password:
        raise HTTPException(422, "Choose a password different from the current one.")
    user.password_hash = hash_password(body.new_password)
    user.must_change_password = False
    db.commit()
    # Fresh token: the old one still carries the "must change password" claim.
    return TokenOut(access_token=create_token(user), user=UserOut.model_validate(user))


@router.get("/demo-accounts", response_model=list[DemoAccount])
def demo_accounts():
    """Seeded demo accounts (no passwords). Empty unless SEED_DEMO_ACCOUNTS is on."""
    if not settings.seed_demo_accounts:
        return []
    from api.seed import DEMO_USERS
    return [DemoAccount(email=e, name=n, role=r, description=d) for e, n, r, *_rest, d in DEMO_USERS]


@router.get("/config")
def public_config():
    """Public, non-secret settings the web app needs (e.g. whether sign-up is open)."""
    return {"allow_self_signup": settings.allow_self_signup, "environment": settings.app_env,
            "demo_accounts": settings.seed_demo_accounts}
