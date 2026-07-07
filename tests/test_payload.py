import pytest

from talordata_google_flights_serp.payload import build_google_flights_payload


def test_build_payload_maps_required_and_optional_fields() -> None:
    payload = build_google_flights_payload(
        {
            "departure_id": "JFK",
            "arrival_id": "LAX",
            "outbound_date": "2026-08-01",
            "return_date": "2026-08-09",
            "currency": "USD",
            "hl": "en",
            "gl": "us",
            "adults": 2,
            "deep_search": True,
        }
    )

    assert payload["engine"] == "google_flights"
    assert payload["departure_id"] == "JFK"
    assert payload["arrival_id"] == "LAX"
    assert payload["outbound_date"] == "2026-08-01"
    assert payload["return_date"] == "2026-08-09"
    assert payload["adults"] == "2"
    assert payload["deep_search"] == "true"


def test_build_payload_requires_trip_fields() -> None:
    with pytest.raises(ValueError):
        build_google_flights_payload({"departure_id": "JFK"})
