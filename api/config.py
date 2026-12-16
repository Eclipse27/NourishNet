"""Runtime configuration from environment variables (see .env.example)."""

import os
import secrets
from dataclasses import dataclass, field
from typing import List

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def _bool(name: str, default: bool) -> bool:
    v = os.getenv(name)
    return default if v is None else v.strip().lower() in ("1", "true", "yes", "on")


@dataclass
class Settings:
    # "production" turns off demo seeding and requires JWT_SECRET.
    app_env: str = field(default_factory=lambda: os.getenv("APP_ENV", "development").strip().lower())
    database_url: str = field(default_factory=lambda: os.getenv(
        "DATABASE_URL", f"sqlite:///{os.path.join(REPO_ROOT, 'nourishnet.db')}"))
    # A random secret is generated per process if none is configured: tokens then
    # stop working on restart, which is acceptable for local development only.
    jwt_secret: str = field(default_factory=lambda: os.getenv("JWT_SECRET") or secrets.token_urlsafe(48))
    jwt_secret_from_env: bool = field(default_factory=lambda: bool(os.getenv("JWT_SECRET")))
    jwt_expire_minutes: int = field(default_factory=lambda: int(os.getenv("JWT_EXPIRE_MINUTES", "480")))
    cors_origins: List[str] = field(default_factory=lambda: [
        o.strip() for o in os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",") if o.strip()])
    seed_on_start: bool = field(default_factory=lambda: _bool("SEED_ON_START", True))
    # Pilot network (17 research sites + 4 vans) and, separately, demo accounts/lots.
    seed_network: bool = field(default_factory=lambda: _bool("SEED_NETWORK", True))
    seed_demo_accounts: bool = field(default_factory=lambda: _bool(
        "SEED_DEMO_ACCOUNTS", os.getenv("APP_ENV", "development").strip().lower() != "production"))
    # First administrator, created at startup if no user with this email exists.
    admin_email: str = field(default_factory=lambda: os.getenv("ADMIN_EMAIL", "").strip().lower())
    admin_password: str = field(default_factory=lambda: os.getenv("ADMIN_PASSWORD", ""))
    admin_name: str = field(default_factory=lambda: os.getenv("ADMIN_NAME", "Administrator"))
    allow_self_signup: bool = field(default_factory=lambda: _bool("ALLOW_SELF_SIGNUP", True))
    create_tables_on_start: bool = field(default_factory=lambda: _bool("CREATE_TABLES_ON_START", True))
    demo_password: str = field(default_factory=lambda: os.getenv("DEMO_PASSWORD", "demo1234"))
    # Toggle the two research flags for live runs (defaults keep audited behaviour).
    enforce_min_drop: bool = field(default_factory=lambda: _bool("ENFORCE_MIN_DROP", False))
    enforce_shift_in_insertion: bool = field(default_factory=lambda: _bool("ENFORCE_SHIFT_IN_INSERTION", False))


    @property
    def is_production(self) -> bool:
        return self.app_env == "production"


settings = Settings()
