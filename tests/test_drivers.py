from datetime import date, timedelta


def driver_payload(email="driver1@example.com", license_number="LIC-001"):
    return {
        "name": "John Driver",
        "email": email,
        "phone": "9876543210",
        "license_number": license_number,
        "license_expiry": str(date.today() + timedelta(days=365)),
        "experience": 5,
        "status": "Active",
    }


def test_admin_can_create_driver(client, admin_token):
    response = client.post(
        "/drivers",
        json=driver_payload(),
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert response.status_code == 201, response.text
    assert response.json()["license_number"] == "LIC-001"


def test_expired_license_is_rejected(client, admin_token):
    payload = driver_payload()
    payload["email"] = "expired@example.com"
    payload["license_number"] = "LIC-EXPIRED"
    payload["license_expiry"] = str(date.today() - timedelta(days=1))

    response = client.post(
        "/drivers",
        json=payload,
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert response.status_code == 400
