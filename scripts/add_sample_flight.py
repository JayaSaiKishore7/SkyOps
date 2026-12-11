from datetime import datetime, timezone

from src.database import SessionLocal
from src.models import Flight

flight = Flight(
    flight_number="AF7300",
    origin="NCE",
    destination="CDG",
    scheduled_departure=datetime(2026, 12, 10, 7, 0, tzinfo=timezone.utc),
    scheduled_arrival=datetime(2026, 12, 10, 8, 30, tzinfo=timezone.utc),
    actual_arrival=datetime(2026, 12, 10, 12, 10, tzinfo=timezone.utc),
    status="delayed",
    disruption_cause="technical",
)

with SessionLocal() as session:
    session.add(flight)
    session.commit()
    print("Saved flight with id:", flight.id)