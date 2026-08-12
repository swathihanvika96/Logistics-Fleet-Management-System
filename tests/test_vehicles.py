def vehicle_payload(number="VH-100"):
    return {
        "vehicle_number": number,
        "vehicle_type": "Truck",
        "model": "Volvo FH",
        "manufacturing_year": 2024,
        "capacity": 20,
        "current_km": 100,
        "status": "Available",
    }


def test_admin_can_create_and_read_vehicle(client, admin_token):
    headers = {"Authorization": f"Bearer {admin_token}"}
    create = client.post("/vehicles", json=vehicle_payload(), headers=headers)
    assert create.status_code == 201, create.text
    vehicle_id = create.json()["id"]

    get_response = client.get(f"/vehicles/{vehicle_id}", headers=headers)
    assert get_response.status_code == 200
    assert get_response.json()["vehicle_number"] == "VH-100"


def test_duplicate_vehicle_number_is_rejected(client, admin_token):
    headers = {"Authorization": f"Bearer {admin_token}"}
    assert client.post("/vehicles", json=vehicle_payload("VH-101"), headers=headers).status_code == 201
    duplicate = client.post("/vehicles", json=vehicle_payload("VH-101"), headers=headers)
    assert duplicate.status_code == 409


def test_vehicle_list_supports_pagination(client, admin_token):
    headers = {"Authorization": f"Bearer {admin_token}"}
    for number in ("VH-102", "VH-103"):
        assert client.post("/vehicles", json=vehicle_payload(number), headers=headers).status_code == 201

    response = client.get("/vehicles?page=1&limit=1", headers=headers)
    assert response.status_code == 200
    body = response.json()
    assert body["current_page"] == 1
    assert body["limit"] == 1
    assert body["total_records"] >= 2
