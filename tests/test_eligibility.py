from datetime import datetime, timedelta, timezone

from src.compensation import compensation_band_eur
from src.eligibility import (
    airline_code,
    check_cause,
    check_disruption,
    check_scope,
    decide,
)

SCHEDULED = datetime(2026, 12, 10, 8, 30, tzinfo=timezone.utc)
IN_SCOPE = check_scope("France", "France", "AF")


def late_by(hours: int, minutes: int = 0) -> datetime:
    return SCHEDULED + timedelta(hours=hours, minutes=minutes)


# --- Full decisions (all checks together) -----------------------------------


def test_technical_delay_3h40_is_eligible():
    checks = [
        IN_SCOPE,
        check_disruption("delayed", SCHEDULED, late_by(3, 40)),
        check_cause("technical"),
    ]
    result = decide(checks, distance=694, within_eu=True)
    assert result.eligible
    assert result.amount_eur == 250
    assert "CJEU Wallentin-Hermann, C-549/07" in result.legal_basis


def test_delay_2h50_is_not_eligible():
    checks = [
        IN_SCOPE,
        check_disruption("delayed", SCHEDULED, late_by(2, 50)),
        check_cause("technical"),
    ]
    result = decide(checks, distance=694, within_eu=True)
    assert not result.eligible
    assert result.amount_eur == 0
    assert "Arrived 2h50 late, which is less than 3 hours." in result.reasons


def test_weather_delay_4h_is_not_eligible():
    checks = [
        IN_SCOPE,
        check_disruption("delayed", SCHEDULED, late_by(4)),
        check_cause("weather"),
    ]
    result = decide(checks, distance=694, within_eu=True)
    assert not result.eligible
    assert result.amount_eur == 0


def test_cancelled_flight_is_eligible():
    checks = [
        IN_SCOPE,
        check_disruption("cancelled", SCHEDULED, None),
        check_cause("crew_shortage"),
    ]
    result = decide(checks, distance=694, within_eu=True)
    assert result.eligible
    assert result.amount_eur == 250
    assert any("14 days" in reason for reason in result.reasons)


# --- Delay check -------------------------------------------------------------


def test_exactly_3h_delay_passes():
    assert check_disruption("delayed", SCHEDULED, late_by(3)).passed


def test_not_landed_yet_fails():
    check = check_disruption("scheduled", SCHEDULED, None)
    assert not check.passed
    assert "not landed yet" in check.reasons[0]


# --- Cause check -------------------------------------------------------------


def test_airline_staff_strike_is_not_extraordinary():
    check = check_cause("airline_staff_strike")
    assert check.passed
    assert "CJEU Krüsemann, C-195/17" in check.legal_basis


def test_atc_strike_is_extraordinary():
    assert not check_cause("atc_strike").passed


def test_unknown_cause_passes_but_asks_for_check():
    check = check_cause("alien_invasion")
    assert check.passed
    assert "should be checked" in check.reasons[0]


def test_missing_cause_passes_but_asks_for_check():
    check = check_cause(None)
    assert check.passed
    assert "should be checked" in check.reasons[0]


# --- Scope check -------------------------------------------------------------


def test_dubai_to_paris_on_eu_airline_is_covered():
    assert check_scope("United Arab Emirates", "France", airline_code("AF663")).passed


def test_dubai_to_paris_on_non_eu_airline_is_not_covered():
    assert not check_scope("United Arab Emirates", "France", airline_code("EK73")).passed


def test_departure_from_norway_is_covered_on_any_airline():
    assert check_scope("Norway", "United Arab Emirates", "EK").passed


# --- Compensation band ---------------------------------------------------------


def test_long_haul_band_outside_eu_is_600():
    assert compensation_band_eur(5000, within_eu=False) == 600


def test_long_flight_within_eu_is_capped_at_400():
    assert compensation_band_eur(3600, within_eu=True) == 400
