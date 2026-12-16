from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from api.db import get_db
from api.models import User
from api.schemas import DemoAccount, LoginRequest, TokenOut, UserOut
from api.security import create_token, get_current_user, verify_password

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=TokenOut)
def login(body: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == body.email.strip().lower()).first()
    if user is None or not user.is_active or not verify_password(body.password, user.password_hash):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Incorrect email or password")
    return TokenOut(access_token=create_token(user), user=UserOut.model_validate(user))


@router.get("/me", response_model=UserOut)
def me(user: User = Depends(get_current_user)):
    return user


@router.get("/demo-accounts", response_model=list[DemoAccount])
def demo_accounts():
    """Public list of the seeded demo accounts (no passwords)."""
    from api.seed import DEMO_USERS
    return [DemoAccount(email=e, name=n, role=r, description=d) for e, n, r, *_rest, d in DEMO_USERS]
