from collections.abc import Iterator
from datetime import UTC, datetime, timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.db import Base, get_session
from app.main import app


@pytest.fixture
def session() -> Iterator[Session]:
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)
    with sessionmaker(bind=engine, expire_on_commit=False)() as session:
        yield session


@pytest.fixture
def client(session: Session) -> Iterator[TestClient]:
    app.dependency_overrides[get_session] = lambda: session
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


def future(days: int = 1, hour: int = 10, minute: int = 0) -> datetime:
    """Una fecha en UTC a cierta hora, a `days` días de hoy."""
    base = datetime.now(UTC) + timedelta(days=days)
    return base.replace(hour=hour, minute=minute, second=0, microsecond=0)


@pytest.fixture
def catalog(client: TestClient) -> dict[str, int]:
    """Crea un profesional, un servicio de 60 minutos y un cliente."""
    professional = client.post(
        "/professionals", json={"name": "Camila Rojas", "specialty": "Kinesiología"}
    ).json()
    service = client.post(
        "/services",
        json={
            "name": "Sesión",
            "duration_minutes": 60,
            "price": 25000,
            "professional_id": professional["id"],
        },
    ).json()
    customer = client.post(
        "/clients", json={"name": "Ana Pérez", "email": "ana@example.com"}
    ).json()
    return {
        "professional_id": professional["id"],
        "service_id": service["id"],
        "client_id": customer["id"],
    }
