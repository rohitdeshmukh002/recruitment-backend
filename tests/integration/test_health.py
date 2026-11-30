import os
from pathlib import Path

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

os.environ["DATABASE_URL"] = "sqlite://"
os.environ["JWT_SECRET"] = "test-secret"
os.environ["UPLOAD_DIR"] = str(Path(__file__).resolve().parents[2] / "uploads")

import common.config as config_mod
config_mod.settings.database_url = "sqlite://"

import common.database as db_mod
engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
db_mod.engine = engine
db_mod.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

from common.database import Base, get_db
from services.auth_service.main import app as auth_app
from services.job_service.main import app as job_app
import services.auth_service.models  # noqa: F401
import services.job_service.models  # noqa: F401

Base.metadata.create_all(bind=engine)
TestingSession = sessionmaker(bind=engine)


def override_get_db():
    db = TestingSession()
    try:
        yield db
    finally:
        db.close()


auth_app.dependency_overrides[get_db] = override_get_db
job_app.dependency_overrides[get_db] = override_get_db
auth_client = TestClient(auth_app)
job_client = TestClient(job_app)


def test_auth_health():
    res = auth_client.get("/health")
    assert res.status_code == 200
    assert res.json()["service"] == "auth"


def test_register_and_create_job():
    res = auth_client.post(
        "/register",
        json={"email": "a@example.com", "password": "password123", "full_name": "A"},
    )
    assert res.status_code == 200
    token = res.json()["access_token"]

    res = job_client.post(
        "/",
        json={"title": "Backend Engineer", "location": "Remote"},
        headers={"Authorization": "Bearer {}".format(token)},
    )
    assert res.status_code == 200
    assert res.json()["title"] == "Backend Engineer"
