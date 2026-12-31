from dataclasses import dataclass, field
from datetime import datetime, timedelta

from sqlalchemy.orm import Session

from src.compensation import (
    EU_COUNTRIES,
    compensation_band_eur,
    flight_distance_km,
    get_airport,
    is_within_eu,
)
from src.models import Flight

REGULATION = "Regulation (EC) 261/2004"

# --- Scope (Art. 3) ---------------------------------------------------------

# Not in the EU, but EU261 applies there too.
EXTRA_COVERED_COUNTRIES = {"Iceland", "Norway", "Switzerland"}
COVERED_COUNTRIES = EU_COUNTRIES | EXTRA_COVERED_COUNTRIES

# Simplified demo list of EU airlines (IATA codes). Edit freely.
# A real system would use a full airline database.
EU_AIRLINE_CODES = {"AF", "KL", "LH", "IB", "FR", "VY", "TO", "AZ"}

# --- Delay (CJEU Sturgeon) --------------------------------------------------

MIN_DELAY = timedelta(hours=3)

# --- Disruption causes (Art. 5(3)) ------------------------------------------

EXTRAORDINARY_CAUSES = {
    "weather",
    "air_traffic_control",
    "atc_strike",
    "security",
    "bird_strike",
    "political_unrest",
}

NOT_EXTRAORDINARY_CAUSES = {
    "technical",
    "crew_shortage",
    "airline_staff_strike",
}

CAUSE_CASE_LAW = {
    "bird_strike": "CJEU Pešková, C-315/15",
    "technical": "CJEU Wallentin-Hermann, C-549/07",
    "airline_staff_strike": "CJEU Krüsemann, C-195/17",
}


@dataclass
class CheckResult:
    passed: bool
    reasons: list[str]
    legal_basis: list[str]


@dataclass
class EligibilityResult:
    eligible: bool
    amount_eur: int
    reasons: list[str] = field(default_factory=list)
    legal_basis: list[str] = field(default_factory=list)


def airline_code(flight_number: str) -> str:
    return flight_number[:2].upper()


def format_duration(duration: timedelta) -> str:
    total_minutes = int(duration.total_seconds() // 60)
    hours, minutes = divmod(total_minutes, 60)
    return f"{hours}h{minutes:02d}"


# --- Pure rule functions (no database) --------------------------------------


def check_scope(origin_country: str, destination_country: str, airline: str) -> CheckResult:
    if origin_country in COVERED_COUNTRIES:
        return CheckResult(
            passed=True,
            reasons=[f"Departs from {origin_country}, so EU261 applies (any airline)."],
            legal_basis=[f"{REGULATION}, Art. 3(1)(a)"],
        )

    if destination_country in COVERED_COUNTRIES and airline in EU_AIRLINE_CODES:
        return CheckResult(
            passed=True,
            reasons=[f"Arrives in {destination_country} on EU airline {airline}, so EU261 applies."],
            legal_basis=[f"{REGULATION}, Art. 3(1)(b)"],
        )

    return CheckResult(
        passed=False,
        reasons=[
            f"Departs from {origin_country} on non-EU airline {airline}, "
            "so EU261 does not apply."
        ],
        legal_basis=[f"{REGULATION}, Art. 3(1)"],
    )


def check_disruption(
    status: str,
    scheduled_arrival: datetime,
    actual_arrival: datetime | None,
) -> CheckResult:
    if status == "cancelled":
        return CheckResult(
            passed=True,
            reasons=[
                "The flight was cancelled.",
                "No compensation is owed if the passenger was told at least 14 days "
                "before departure. This is not checked yet.",
            ],
            legal_basis=[f"{REGULATION}, Art. 5(1)(c)"],
        )

    if actual_arrival is None:
        return CheckResult(
            passed=False,
            reasons=["The flight has not landed yet, so the arrival delay is unknown."],
            legal_basis=[],
        )

    delay = actual_arrival - scheduled_arrival
    sturgeon = "CJEU Sturgeon, C-402/07 and C-432/07"

    if delay >= MIN_DELAY:
        return CheckResult(
            passed=True,
            reasons=[f"Arrived {format_duration(delay)} late, which is 3 hours or more."],
            legal_basis=[sturgeon],
        )

    if delay <= timedelta(0):
        message = "The flight arrived on time."
    else:
        message = f"Arrived {format_duration(delay)} late, which is less than 3 hours."
    return CheckResult(passed=False, reasons=[message], legal_basis=[sturgeon])


def check_cause(cause: str | None) -> CheckResult:
    legal_basis = [f"{REGULATION}, Art. 5(3)"]
    if cause in CAUSE_CASE_LAW:
        legal_basis.append(CAUSE_CASE_LAW[cause])

    if not cause:
        return CheckResult(
            passed=True,
            reasons=["No disruption cause is recorded. It should be checked."],
            legal_basis=legal_basis,
        )

    if cause in EXTRAORDINARY_CAUSES:
        return CheckResult(
            passed=False,
            reasons=[f"Cause '{cause}' is an extraordinary circumstance, so no compensation is owed."],
            legal_basis=legal_basis,
        )

    if cause in NOT_EXTRAORDINARY_CAUSES:
        return CheckResult(
            passed=True,
            reasons=[f"Cause '{cause}' is not an extraordinary circumstance."],
            legal_basis=legal_basis,
        )

    return CheckResult(
        passed=True,
        reasons=[f"Cause '{cause}' is unknown. Treated as not extraordinary, but it should be checked."],
        legal_basis=legal_basis,
    )


def decide(checks: list[CheckResult], distance: float, within_eu: bool) -> EligibilityResult:
    result = EligibilityResult(eligible=True, amount_eur=0)

    for check in checks:
        result.reasons.extend(check.reasons)
        result.legal_basis.extend(check.legal_basis)
        if not check.passed:
            result.eligible = False

    if result.eligible:
        result.amount_eur = compensation_band_eur(distance, within_eu)
        result.reasons.append(
            f"Distance is {round(distance)} km, so the compensation band is {result.amount_eur} EUR."
        )
        result.legal_basis.append(f"{REGULATION}, Art. 7(1)")

    return result


# --- Main function (uses the database) --------------------------------------


def check_eligibility(session: Session, flight: Flight) -> EligibilityResult:
    origin = get_airport(session, flight.origin)
    destination = get_airport(session, flight.destination)

    checks = [
        check_scope(origin.country, destination.country, airline_code(flight.flight_number)),
        check_disruption(flight.status, flight.scheduled_arrival, flight.actual_arrival),
        check_cause(flight.disruption_cause),
    ]

    return decide(
        checks,
        distance=flight_distance_km(session, flight),
        within_eu=is_within_eu(session, flight),
    )
