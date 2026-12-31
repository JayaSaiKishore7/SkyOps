from sqlalchemy import select

from src.compensation import compensation_band_eur, flight_distance_km, is_within_eu
from src.database import SessionLocal
from src.models import Flight

with SessionLocal() as session:
    flights = session.scalars(select(Flight)).all()

    for flight in flights:
        distance = flight_distance_km(session, flight)
        band = compensation_band_eur(distance, is_within_eu(session, flight))

        if flight.actual_arrival is None:
            delay = "not landed yet"
        else:
            delay = flight.actual_arrival - flight.scheduled_arrival

        print(
            flight.flight_number,
            flight.origin, "->", flight.destination,
            "| distance:", round(distance), "km",
            "| delay:", delay,
            "| possible compensation:", band, "EUR",
        )
