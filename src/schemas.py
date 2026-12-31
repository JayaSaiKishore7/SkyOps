from datetime import datetime

from pydantic import BaseModel, ConfigDict


class AirportOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    code: str
    name: str
    city: str
    country: str
    latitude: float
    longitude: float


class FlightOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    flight_number: str
    origin: str
    destination: str
    scheduled_departure: datetime
    scheduled_arrival: datetime
    actual_arrival: datetime | None
    status: str
    disruption_cause: str | None


class EligibilityOut(BaseModel):
    flight_number: str
    eligible: bool
    amount_eur: int
    reasons: list[str]
    legal_basis: list[str]
