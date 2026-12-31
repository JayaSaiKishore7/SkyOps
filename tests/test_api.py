from collections.abc import Iterator
from datetime import datetime, timezone

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from src.api.main import app, get_db
from src.database import Base
from src.models import Airport, Flight

test_engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestSessionLocal = sessionmaker(bind=test_engine, autoflush=False, expire_on_commit=False)


def override_get_db() -> Iterator[Session]:
    session = TestSessionLocal()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture
def client() -> Iterator[TestClient]:
    Base.metadata.create_all(test_engine)

    with TestSessionLocal() as session:
        session.add_all([
            Airport(code="NCE", name="Nice Côte d'Azur", city="Nice", country="France",
                    latitude=43.6584, longitude=7.2159),
            Airport(code="CDG", name="Paris Charles de Gaulle", city="Paris", country="France",
                    latitude=49.0097, longitude=2.5479),
            Flight(
                flight_number="AF7300",
                origin="NCE",
                destination="CDG",
                scheduled_departure=datetime(2026, 12, 10, 7, 0, tzinfo=timezone.utc),
                scheduled_arrival=datetime(2026, 12, 10, 8, 30, tzinfo=timezone.utc),
                actual_arrival=datetime(2026, 12, 10, 12, 10, tzinfo=timezone.utc),
                status="delayed",
                disruption_cause="technical",
            ),
            Flight(
                flight_number="AF9999",
                origin="NCE",
                destination="XYZ",
                scheduled_departure=datetime(2026, 12, 11, 7, 0, tzinfo=timezone.utc),
                scheduled_arrival=datetime(2026, 12, 11, 8, 30, tzinfo=timezone.utc),
                actual_arrival=None,
                status="scheduled",
                disruption_cause=None,
            ),
        ])
        session.commit()

    app.dependency_overrides[get_db] = override_get_db
    yield TestClient(app)

    app.dependency_overrides.clear()
    Base.metadata.drop_all(test_engine)


def test_health_returns_ok(client: TestClient):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_get_flight_returns_the_flight(client: TestClient):
    response = client.get("/flights/AF7300")
    assert response.status_code == 200
    data = response.json()
    assert data["flight_number"] == "AF7300"
    assert data["origin"] == "NCE"
    assert data["destination"] == "CDG"


def test_unknown_flight_returns_404(client: TestClient):
    response = client.get("/flights/ZZ0000")
    assert response.status_code == 404
    assert response.json()["detail"] == "Flight 'ZZ0000' was not found"


def test_list_airports(client: TestClient):
    response = client.get("/airports")
    assert response.status_code == 200
    assert [airport["code"] for airport in response.json()] == ["CDG", "NCE"]


def test_eligibility_for_3h40_technical_delay(client: TestClient):
    response = client.get("/flights/AF7300/eligibility")
    assert response.status_code == 200
    data = response.json()
    assert data["flight_number"] == "AF7300"
    assert data["eligible"] is True
    assert data["amount_eur"] == 250


def test_eligibility_with_missing_airport_returns_clear_error(client: TestClient):
    response = client.get("/flights/AF9999/eligibility")
    assert response.status_code == 500
    assert "XYZ" in response.json()["detail"]
