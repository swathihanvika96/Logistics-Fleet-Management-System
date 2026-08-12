import os
from pathlib import Path

TEST_DB = Path("test_logistics.db")
os.environ["DATABASE_URL"] = f"sqlite:///{TEST_DB}"

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base, get_db
from app.main import app

engine = create_engine(
    f"sqlite:///{TEST_DB}",
    connect_args={"check_same_thread": False},
)
TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


@pytest.fixture(scope="session", autouse=True)
def database():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)
    if TEST_DB.exists():
        TEST_DB.unlink()


@pytest.fixture
def db():
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.rollback()
        session.close()


@pytest.fixture
def client():
    def override_get_db():
        session = TestingSessionLocal()
        try:
            yield session
        finally:
            session.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def admin_token(client):
    response = client.post(
        "/auth/register",
        json={
            "name": "Test Admin",
            "email": "admin@test.com",
            "password": "Admin123!",
            "role": "Admin",
        },
    )
    assert response.status_code == 201, response.text

    response = client.post(
        "/auth/login",
        data={"username": "admin@test.com", "password": "Admin123!"},
    )
    assert response.status_code == 200, response.text
    return response.json()["access_token"]


@pytest.fixture
def driver_token(client):
    response = client.post(
        "/auth/register",
        json={
            "name": "Test Driver",
            "email": "driver@test.com",
            "password": "Driver123!",
            "role": "Driver",
        },
    )
    assert response.status_code == 201, response.text

    response = client.post(
        "/auth/login",
        data={"username": "driver@test.com", "password": "Driver123!"},
    )
    assert response.status_code == 200, response.text
    return response.json()["access_token"]
