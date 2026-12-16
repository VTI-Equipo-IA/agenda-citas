from fastapi.testclient import TestClient


def test_health(client: TestClient):
    assert client.get("/health").json() == {"status": "ok"}


def test_create_and_get_professional(client: TestClient):
    created = client.post("/professionals", json={"name": "Tomás", "specialty": "Nutrición"})
    assert created.status_code == 201
    fetched = client.get(f"/professionals/{created.json()['id']}")
    assert fetched.json()["specialty"] == "Nutrición"


def test_list_professionals_sorted_by_name(client: TestClient):
    client.post("/professionals", json={"name": "Zoe", "specialty": "A"})
    client.post("/professionals", json={"name": "Ana", "specialty": "B"})
    names = [p["name"] for p in client.get("/professionals").json()]
    assert names == ["Ana", "Zoe"]


def test_unknown_professional_returns_404(client: TestClient):
    assert client.get("/professionals/999").status_code == 404


def test_client_email_is_unique_case_insensitive(client: TestClient):
    first = client.post("/clients", json={"name": "Ana", "email": "ana@example.com"})
    assert first.status_code == 201
    duplicate = client.post("/clients", json={"name": "Ana 2", "email": "ANA@example.com"})
    assert duplicate.status_code == 409


def test_client_requires_valid_email(client: TestClient):
    response = client.post("/clients", json={"name": "Ana", "email": "no-es-correo"})
    assert response.status_code == 422


def test_get_and_list_clients(client: TestClient):
    created = client.post("/clients", json={"name": "Luis", "email": "luis@example.com"}).json()
    assert client.get(f"/clients/{created['id']}").json()["name"] == "Luis"
    assert len(client.get("/clients").json()) == 1
    assert client.get("/clients/999").status_code == 404


def test_service_requires_existing_professional(client: TestClient):
    response = client.post(
        "/services",
        json={"name": "Sesión", "duration_minutes": 30, "price": 1000, "professional_id": 999},
    )
    assert response.status_code == 404


def test_service_duration_must_be_positive(client: TestClient, catalog: dict[str, int]):
    response = client.post(
        "/services",
        json={
            "name": "Sesión",
            "duration_minutes": 0,
            "price": 1000,
            "professional_id": catalog["professional_id"],
        },
    )
    assert response.status_code == 422


def test_get_and_list_services(client: TestClient, catalog: dict[str, int]):
    service = client.get(f"/services/{catalog['service_id']}").json()
    assert service["duration_minutes"] == 60
    assert len(client.get("/services").json()) == 1
    assert client.get("/services/999").status_code == 404
