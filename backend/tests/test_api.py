import os
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

# Add backend to sys.path
BACKEND_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND_DIR))

# Use a dedicated test SQLite DB
os.environ["DATABASE_URL"] = "sqlite:///./test_research_brief.db"

from app.database import Base, engine  # noqa: E402
from app.main import app, bootstrap_admin  # noqa: E402
from app.services.pdf_service import generate_report_pdf  # noqa: E402


@pytest.fixture(scope="module", autouse=True)
def setup_db():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    bootstrap_admin()
    yield
    Base.metadata.drop_all(bind=engine)
    test_db = Path("test_research_brief.db")
    if test_db.exists():
        test_db.unlink()


client = TestClient(app)


def test_health_check():
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"


def test_auth_and_rbac_flow():
    # Register Researcher A
    reg = client.post(
        "/auth/register",
        json={"name": "Alice Researcher", "email": "alice@test.com", "password": "Password123!"},
    )
    assert reg.status_code == 201
    token = reg.json()["verification_token"]

    # Verify email
    ver = client.post("/auth/verify-email", json={"token": token})
    assert ver.status_code == 200

    # Login
    login = client.post("/auth/login", json={"email": "alice@test.com", "password": "Password123!"})
    assert login.status_code == 200
    assert login.json()["user"]["role"] == "researcher"

    # Me
    me = client.get("/auth/me")
    assert me.status_code == 200
    assert me.json()["email"] == "alice@test.com"
    assert me.json()["email_verified"] is True

    # Researcher cannot access admin
    admin_res = client.get("/admin/dashboard")
    assert admin_res.status_code == 403

    # Forgot & Reset Password
    fp = client.post("/auth/forgot-password", json={"email": "alice@test.com"})
    assert fp.status_code == 200
    reset_tok = fp.json()["reset_token"]
    rp = client.post("/auth/reset-password", json={"token": reset_tok, "new_password": "NewPassword123!"})
    assert rp.status_code == 200

    # Login with new password
    login2 = client.post("/auth/login", json={"email": "alice@test.com", "password": "NewPassword123!"})
    assert login2.status_code == 200


def test_pdf_generation():
    pdf_bytes = generate_report_pdf(
        title="Test Market Brief",
        content={
            "research_scope": "EV Market | India | 2024-2026",
            "executive_summary": "The Indian EV market is growing rapidly [S1].",
            "market_overview": "Strong policy support drives adoption.",
            "key_statistics": [
                {"label": "EV Sales Growth", "value": "45%", "period": "2024", "source_id": 1, "verification_status": "Verified"}
            ],
            "trends": ["Two-wheeler electrification"],
            "opportunities": ["Battery localization"],
            "challenges": ["Charging infrastructure"],
            "conclusion": "Positive outlook.",
            "references": [{"source_id": 1, "title": "IBEF Report", "publisher": "ibef.org", "url": "https://ibef.org"}],
        },
        version=1,
        approval_status="approved",
    )
    assert pdf_bytes.startswith(b"%PDF")
