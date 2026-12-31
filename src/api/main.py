from collections.abc import Iterator

from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy import select, text
from sqlalchemy.orm import Session

from src.config import get_settings
from src.database import SessionLocal
from src.eligibility import check_eligibility
from src.models import Airport, Flight
from src.schemas import AirportOut, EligibilityOut, FlightOut

settings = get_settings()

app = FastAPI(title=settings.app_name, version="0.1.0")


def get_db() -> Iterator[Session]:
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()


def find_flight(session: Session, flight_number: str) -> Flight:
    query = (
        select(Flight)
        .where(Flight.flight_number == flight_number.upper())
        .order_by(Flight.scheduled_departure.desc())
        .limit(1)
    )
    flight = session.scalars(query).first()
    if flight is None:
        raise HTTPException(status_code=404, detail=f"Flight '{flight_number}' was not found")
    return flight


@app.get("/health")
def health(session: Session = Depends(get_db)) -> dict[str, str]:
    session.execute(text("SELECT 1"))
    return {"status": "ok"}


@app.get("/airports", response_model=list[AirportOut])
def list_airports(session: Session = Depends(get_db)) -> list[Airport]:
    return list(session.scalars(select(Airport).order_by(Airport.code)))


@app.get("/flights", response_model=list[FlightOut])
def list_flights(session: Session = Depends(get_db)) -> list[Flight]:
    return list(session.scalars(select(Flight).order_by(Flight.scheduled_departure)))


@app.get("/flights/{flight_number}", response_model=FlightOut)
def get_flight(flight_number: str, session: Session = Depends(get_db)) -> Flight:
    return find_flight(session, flight_number)


@app.get("/flights/{flight_number}/eligibility", response_model=EligibilityOut)
def get_eligibility(flight_number: str, session: Session = Depends(get_db)) -> EligibilityOut:
    flight = find_flight(session, flight_number)
    try:
        result = check_eligibility(session, flight)
    except ValueError as error:
        raise HTTPException(status_code=500, detail=f"Data problem: {error}")

    return EligibilityOut(
        flight_number=flight.flight_number,
        eligible=result.eligible,
        amount_eur=result.amount_eur,
        reasons=result.reasons,
        legal_basis=result.legal_basis,
    )
