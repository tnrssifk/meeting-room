import pytest
from fastapi.testclient import TestClient

import app as app_module
from booking_service import BookingService


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setattr(app_module, "service", BookingService(["A", "B"]))

    return TestClient(app_module.app)


def test_create_booking(client):
    response = client.post(
        "/bookings", json={"id": "b1", "room": "A", "start": 10, "end": 12}
    )

    assert response.status_code == 201
    assert response.json() == {"id": "b1"}


def test_get_state(client):
    client.post("/bookings", json={"id": "b1", "room": "A", "start": 10, "end": 12})

    response = client.get("/state")

    assert response.status_code == 200
    assert response.json() == {"active_ids": ["b1"]}


def test_delete_booking(client):
    client.post("/bookings", json={"id": "b1", "room": "A", "start": 10, "end": 12})

    response = client.delete("/bookings/b1")

    assert response.status_code == 204
    assert response.content == b""
    assert client.get("/state").json() == {"active_ids": []}


def test_duplicate_id_api(client):
    data = {"id": "b1", "room": "A", "start": 10, "end": 12}

    client.post("/bookings", json=data)
    response = client.post("/bookings", json=data)

    assert response.status_code == 409
    assert response.json() == {"detail": "duplicate_id"}
    assert client.get("/state").json() == {"active_ids": ["b1"]}


def test_unknown_room_api(client):
    response = client.post(
        "/bookings", json={"id": "b1", "room": "C", "start": 10, "end": 12}
    )

    assert response.status_code == 404
    assert response.json() == {"detail": "unknown_room"}
    assert client.get("/state").json() == {"active_ids": []}


def test_invalid_interval_api(client):
    response = client.post(
        "/bookings", json={"id": "b1", "room": "A", "start": 12, "end": 10}
    )

    assert response.status_code == 422
    assert response.json() == {"detail": "invalid_interval"}
    assert client.get("/state").json() == {"active_ids": []}


def test_overlap_api(client):
    client.post("/bookings", json={"id": "b1", "room": "A", "start": 10, "end": 12})

    response = client.post(
        "/bookings", json={"id": "b2", "room": "A", "start": 11, "end": 13}
    )

    assert response.status_code == 409
    assert response.json() == {"detail": "overlap"}
    assert client.get("/state").json() == {"active_ids": ["b1"]}


def test_not_active_api(client):
    response = client.delete("/bookings/b1")

    assert response.status_code == 404
    assert response.json() == {"detail": "not_active"}
    assert client.get("/state").json() == {"active_ids": []}


def test_missing_required_field(client):
    response = client.post("/bookings", json={"id": "b1", "room": "A", "start": 10})

    assert response.status_code == 422
    assert client.get("/state").json() == {"active_ids": []}


def test_malformed_json(client):
    response = client.post(
        "/bookings",
        content='{"id": "b1", "room":',
        headers={"Content-Type": "application/json"},
    )

    assert response.status_code == 422
    assert client.get("/state").json() == {"active_ids": []}


def test_control_scenario(client):
    
    first = client.post(
        "/bookings", json={"id": "b1", "room": "A", "start": 10, "end": 12}
    )
    assert first.status_code == 201

    
    overlap = client.post(
        "/bookings", json={"id": "b2", "room": "A", "start": 11, "end": 12}
    )
    assert overlap.status_code == 409

    
    adjacent = client.post(
        "/bookings", json={"id": "b3", "room": "A", "start": 12, "end": 13}
    )
    assert adjacent.status_code == 201

    
    another_room = client.post(
        "/bookings", json={"id": "b4", "room": "B", "start": 10, "end": 12}
    )
    assert another_room.status_code == 201

    
    cancelled = client.delete("/bookings/b1")
    assert cancelled.status_code == 204

    
    replacement = client.post(
        "/bookings", json={"id": "b5", "room": "A", "start": 10, "end": 12}
    )
    assert replacement.status_code == 201

    state = client.get("/state")
    assert state.json() == {"active_ids": ["b3", "b4", "b5"]}
