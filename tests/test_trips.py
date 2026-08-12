from datetime import date, timedelta


def setup_trip_dependencies(client, admin_token):
    headers = {"Authorization": f"Bearer {admin_token}"}

    vehicle = client.post(
        "/vehicles",
        json={
            "vehicle_number": "TRIP-VH-001",
            "vehicle_type": "Truck",
            "model": "Test Truck",
            "manufacturing_year": 2024,
            "capacity": 10,
            "current_km": 0,
            "status": "Available",
        },
        headers=headers,
    )
    assert vehicle.status_code == 201, vehicle.text

    driver = client.post(
        "/drivers",
        json={
            "name": "Trip Driver",
            "email": "tripdriver@example.com",
            "phone": "9876543210",
            "license_number": "TRIP-LIC-001",
            "license_expiry": str(date.today() + timedelta(days=365)),
            "experience": 4,
            "status": "Active",
        },
        headers=headers,
    )
    assert driver.status_code == 201, driver.text

    return vehicle.json()["id"], driver.json()["id"], headers


def test_create_and_complete_trip(client, admin_token):
    vehicle_id, driver_id, headers = setup_trip_dependencies(client, admin_token)
    payload = {
        "vehicle_id": vehicle_id,
        "driver_id": driver_id,
        "source": "Bangalore",
        "destination": "Chennai",
        "start_date": str(date.today()),
        "expected_delivery_date": str(date.today() + timedelta(days=2)),
        "distance": 350,
    }

    created = client.post("/trips", json=payload, headers=headers)
    assert created.status_code == 201, created.text
    trip_id = created.json()["id"]
    assert created.json()["trip_status"] == "Scheduled"

    started = client.put(f"/trips/{trip_id}/start", headers=headers)
    assert started.status_code == 200, started.text
    assert started.json()["trip_status"] == "Started"

    completed = client.put(f"/trips/{trip_id}/complete", headers=headers)
    assert completed.status_code == 200, completed.text
    assert completed.json()["trip_status"] == "Delivered"
