from sqlalchemy import select

from src.database import SessionLocal
from src.models import Flight

with SessionLocal() as session:
    flights = session.scalars(select(Flight)).all()

    for flight in flights:
        if flight.actual_arrival is None:
            print(flight.flight_number, "has not landed yet")
            continue

        delay = flight.actual_arrival - flight.scheduled_arrival
        print(flight.flight_number, flight.origin, "->", flight.destination, "| delay:", delay)