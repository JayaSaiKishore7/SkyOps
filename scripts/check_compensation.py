from sqlalchemy import select

from src.compensation import flight_distance_km
from src.database import SessionLocal
from src.eligibility import check_eligibility
from src.models import Flight

with SessionLocal() as session:
    flights = session.scalars(select(Flight)).all()

    for flight in flights:
        distance = flight_distance_km(session, flight)
        result = check_eligibility(session, flight)

        if flight.actual_arrival is None:
            delay = "not landed yet"
        else:
            delay = flight.actual_arrival - flight.scheduled_arrival

        print(
            flight.flight_number,
            flight.origin, "->", flight.destination,
            "| distance:", round(distance), "km",
            "| delay:", delay,
        )
        print("  Eligible:", "yes" if result.eligible else "no")
        print("  Estimated compensation:", result.amount_eur, "EUR")
        print("  Reasons:")
        for reason in result.reasons:
            print("    -", reason)
        print("  Legal basis:")
        for reference in result.legal_basis:
            print("    -", reference)
        print()
