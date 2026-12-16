import os
import tempfile

import pytest

_DB = os.path.join(tempfile.mkdtemp(prefix="nn_api_test_"), "test.db")
# TEST_DATABASE_URL (e.g. a CI PostgreSQL service) overrides the temporary SQLite file.
os.environ["DATABASE_URL"] = os.environ.get("TEST_DATABASE_URL") or f"sqlite:///{_DB}"
os.environ["JWT_SECRET"] = "test-secret-not-for-production-0123456789abcdef"
os.environ["SEED_ON_START"] = "true"
os.environ["DEMO_PASSWORD"] = "demo1234"
os.environ["SEED_DEMO_ACCOUNTS"] = "true"
os.environ["ADMIN_EMAIL"] = "owner@example.org"
os.environ["ADMIN_PASSWORD"] = "Owner-pass-2026"

from fastapi.testclient import TestClient  # noqa: E402

from api.main import app  # noqa: E402

PASSWORD = "demo1234"
EMAILS = {
    "admin": "admin@demo.nourishnet.local",
    "dispatcher": "dispatch@demo.nourishnet.local",
    "donor": "donor.d03@demo.nourishnet.local",
    "ngo": "ngo.n03@demo.nourishnet.local",
    "driver": "driver.v04@demo.nourishnet.local",
}


@pytest.fixture(scope="session")
def client():
    with TestClient(app) as c:
        yield c


@pytest.fixture(scope="session")
def tokens(client):
    out = {}
    for role, email in EMAILS.items():
        r = client.post("/auth/login", json={"email": email, "password": PASSWORD})
        assert r.status_code == 200, r.text
        out[role] = {"Authorization": "Bearer " + r.json()["access_token"]}
    return out


@pytest.fixture(autouse=True)
def _reset_rate_limits():
    from api import ratelimit
    ratelimit.reset()
    yield
