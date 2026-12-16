from datetime import UTC, datetime, timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app import scheduling
from tests.conftest import future


def book(client: TestClient, catalog: dict[str, int], start: datetime, **extra):
    payload = {
        "client_id": catalog["client_id"],
        "service_id": catalog["service_id"],
        "start_at": start.isoformat(),
        **extra,
    }
    return client.post("/appointments", json=payload)


def test_create_appointment_computes_end_from_service(client, catalog):
    response = book(client, catalog, future(hour=10), notes="Primera sesión")
    assert response.status_code == 201
    body = response.json()
    start = datetime.fromisoformat(body["start_at"])
    end = datetime.fromisoformat(body["end_at"])
    assert end - start == timedelta(minutes=60)
    assert body["status"] == "scheduled"
    assert body["professional_id"] == catalog["professional_id"]


def test_start_is_stored_in_utc(client, catalog):
    santiago = timezone_offset(-3)
    local_start = future(hour=10).astimezone(santiago)
    body = book(client, catalog, local_start).json()
    assert datetime.fromisoformat(body["start_at"]) == local_start
    assert datetime.fromisoformat(body["start_at"]).utcoffset() == timedelta(0)


def test_start_without_timezone_is_rejected(client, catalog):
    naive = future().replace(tzinfo=None)
    assert book(client, catalog, naive).status_code == 422


def test_appointment_in_the_past_is_rejected(client, catalog):
    past = datetime.now(UTC) - timedelta(hours=1)
    assert book(client, catalog, past).status_code == 422


@pytest.mark.parametrize("offset_minutes", [0, 30, -30, 59, -59])
def test_overlapping_appointment_is_rejected(client, catalog, offset_minutes):
    start = future(hour=10)
    assert book(client, catalog, start).status_code == 201
    overlapping = start + timedelta(minutes=offset_minutes)
    assert book(client, catalog, overlapping).status_code == 409


def test_back_to_back_appointments_are_allowed(client, catalog):
    start = future(hour=10)
    assert book(client, catalog, start).status_code == 201
    assert book(client, catalog, start + timedelta(minutes=60)).status_code == 201
    assert book(client, catalog, start - timedelta(minutes=60)).status_code == 201


def test_cancelled_appointment_frees_the_slot(client, catalog):
    start = future(hour=10)
    first = book(client, catalog, start).json()
    client.patch(f"/appointments/{first['id']}/status", json={"status": "cancelled"})
    assert book(client, catalog, start).status_code == 201


def test_other_professional_is_not_a_conflict(client, catalog):
    other = client.post("/professionals", json={"name": "Tomás", "specialty": "Nutrición"})
    other_service = client.post(
        "/services",
        json={
            "name": "Control",
            "duration_minutes": 30,
            "price": 18000,
            "professional_id": other.json()["id"],
        },
    ).json()
    start = future(hour=10)
    assert book(client, catalog, start).status_code == 201
    assert book(client, {**catalog, "service_id": other_service["id"]}, start).status_code == 201


def test_unknown_client_or_service_returns_404(client, catalog):
    assert book(client, {**catalog, "client_id": 999}, future()).status_code == 404
    assert book(client, {**catalog, "service_id": 999}, future()).status_code == 404


def test_list_appointments_sorted_by_start(client, catalog):
    book(client, catalog, future(days=2))
    book(client, catalog, future(days=1))
    starts = [a["start_at"] for a in client.get("/appointments").json()]
    assert starts == sorted(starts)


def test_get_appointment(client, catalog):
    created = book(client, catalog, future()).json()
    assert client.get(f"/appointments/{created['id']}").json()["id"] == created["id"]
    assert client.get("/appointments/999").status_code == 404


@pytest.mark.parametrize("new_status", ["completed", "cancelled"])
def test_scheduled_appointment_can_change_status(client, catalog, new_status):
    created = book(client, catalog, future()).json()
    response = client.patch(f"/appointments/{created['id']}/status", json={"status": new_status})
    assert response.status_code == 200
    assert response.json()["status"] == new_status


@pytest.mark.parametrize("final_status", ["completed", "cancelled"])
def test_final_states_cannot_change(client, catalog, final_status):
    created = book(client, catalog, future()).json()
    url = f"/appointments/{created['id']}/status"
    client.patch(url, json={"status": final_status})
    assert client.patch(url, json={"status": "scheduled"}).status_code == 422


def test_change_status_of_unknown_appointment(client):
    response = client.patch("/appointments/999/status", json={"status": "cancelled"})
    assert response.status_code == 404


def test_invalid_status_value_is_rejected(client, catalog):
    created = book(client, catalog, future()).json()
    response = client.patch(f"/appointments/{created['id']}/status", json={"status": "lost"})
    assert response.status_code == 422


def test_scheduling_uses_injected_now(session: Session, client, catalog):
    start = future(days=1)
    later_now = start + timedelta(minutes=1)
    with pytest.raises(scheduling.InvalidAppointmentError):
        scheduling.create_appointment(
            session, catalog["client_id"], catalog["service_id"], start, now=later_now
        )


def timezone_offset(hours: int):
    from datetime import timezone

    return timezone(timedelta(hours=hours))
