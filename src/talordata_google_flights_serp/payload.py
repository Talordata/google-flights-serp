from collections.abc import Mapping
from typing import Any


SUPPORTED_FIELDS = {
    "q",
    "departure_id",
    "arrival_id",
    "outbound_date",
    "return_date",
    "currency",
    "hl",
    "gl",
    "type",
    "travel_class",
    "adults",
    "children",
    "infants_in_seat",
    "infants_on_lap",
    "stops",
    "bags",
    "max_price",
    "sort_by",
    "deep_search",
    "no_cache",
}


def _stringify(value: Any) -> str | None:
    if value is None:
        return None
    if isinstance(value, bool):
        return "true" if value else "false"
    text = str(value).strip()
    return text or None


def build_google_flights_payload(params: Mapping[str, Any]) -> dict[str, str]:
    departure_id = _stringify(params.get("departure_id"))
    arrival_id = _stringify(params.get("arrival_id"))
    outbound_date = _stringify(params.get("outbound_date"))
    if not departure_id or not arrival_id or not outbound_date:
        raise ValueError("Google Flights SERP requests require departure_id, arrival_id, and outbound_date.")

    payload = {
        "engine": "google_flights",
        "json": "2",
        "output_format": "json",
        "departure_id": departure_id,
        "arrival_id": arrival_id,
        "outbound_date": outbound_date,
        "currency": _stringify(params.get("currency")) or "USD",
        "hl": _stringify(params.get("hl")) or "en",
        "gl": _stringify(params.get("gl")) or "us",
    }

    query = _stringify(params.get("q") or params.get("query"))
    if query:
        payload["q"] = query

    for key in SUPPORTED_FIELDS:
        if key in {"q", "departure_id", "arrival_id", "outbound_date", "currency", "hl", "gl"}:
            continue
        value = _stringify(params.get(key))
        if value is not None:
            payload[key] = value

    return payload
