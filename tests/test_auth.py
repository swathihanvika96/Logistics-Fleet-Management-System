def test_register_and_login(client):
    register = client.post(
        "/auth/register",
        json={
            "name": "Alice Admin",
            "email": "alice@example.com",
            "password": "Strong123!",
            "role": "Admin",
        },
    )
    assert register.status_code == 201
    assert register.json()["email"] == "alice@example.com"

    login = client.post(
        "/auth/login",
        data={"username": "alice@example.com", "password": "Strong123!"},
    )
    assert login.status_code == 200
    assert login.json()["token_type"] == "bearer"
    assert login.json()["access_token"]


def test_invalid_login_is_rejected(client):
    client.post(
        "/auth/register",
        json={
            "name": "Bob User",
            "email": "bob@example.com",
            "password": "Strong123!",
            "role": "Driver",
        },
    )
    response = client.post(
        "/auth/login",
        data={"username": "bob@example.com", "password": "wrong-password"},
    )
    assert response.status_code == 401


def test_me_requires_authentication(client):
    response = client.get("/auth/me")
    assert response.status_code == 401


def test_me_returns_current_user(client, admin_token):
    response = client.get(
        "/auth/me",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert response.status_code == 200
    assert response.json()["role"] == "Admin"


def test_role_based_access_is_enforced(client, driver_token):
    response = client.post(
        "/vehicles",
        json={
            "vehicle_number": "VH-001",
            "vehicle_type": "Truck",
            "model": "Test",
            "manufacturing_year": 2024,
            "capacity": 10,
            "current_km": 0,
            "status": "Available",
        },
        headers={"Authorization": f"Bearer {driver_token}"},
    )
    assert response.status_code == 403
