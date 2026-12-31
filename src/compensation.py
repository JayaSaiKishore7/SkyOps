from sqlalchemy.orm import Session

from src.distance import distance_km
from src.models import Airport, Flight

EU_COUNTRIES = {
    "Austria", "Belgium", "Bulgaria", "Croatia", "Cyprus", "Czechia", "Denmark",
    "Estonia", "Finland", "France", "Germany", "Greece", "Hungary", "Ireland",
    "Italy", "Latvia", "Lithuania", "Luxembourg", "Malta", "Netherlands",
    "Poland", "Portugal", "Romania", "Slovakia", "Slovenia", "Spain", "Sweden",
}


def compensation_band_eur(distance: float, within_eu: bool) -> int:
    if distance <= 1500:
        return 250
    if within_eu:
        return 400
    if distance <= 3500:
        return 400
    return 600


def get_airport(session: Session, code: str) -> Airport:
    airport = session.get(Airport, code)
    if airport is None:
        raise ValueError(f"Airport '{code}' was not found in the database")
    return airport


def flight_distance_km(session: Session, flight: Flight) -> float:
    origin = get_airport(session, flight.origin)
    destination = get_airport(session, flight.destination)
    return distance_km(
        origin.latitude, origin.longitude,
        destination.latitude, destination.longitude,
    )


def is_within_eu(session: Session, flight: Flight) -> bool:
    origin = get_airport(session, flight.origin)
    destination = get_airport(session, flight.destination)
    return origin.country in EU_COUNTRIES and destination.country in EU_COUNTRIES
