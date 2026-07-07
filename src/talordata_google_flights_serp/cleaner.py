from collections.abc import Mapping, Sequence
import json
from typing import Any

from talordata_google_flights_serp.models import FlightItem, FlightSegment


def _parse_json_mapping(value: Any) -> Mapping[str, Any] | None:
    if not isinstance(value, str) or not value.strip():
        return None
    try:
        parsed = json.loads(value)
    except ValueError:
        return None
    if isinstance(parsed, Mapping):
        return parsed
    return None


def unwrap_serp_response(value: Any) -> Mapping[str, Any]:
    parsed = _parse_json_mapping(value)
    if parsed is not None:
        return unwrap_serp_response(parsed)
    if not isinstance(value, Mapping):
        return {}
    if isinstance(value.get("json"), Mapping):
        return unwrap_serp_response(value["json"])
    parsed_json = _parse_json_mapping(value.get("json"))
    if parsed_json is not None:
        return unwrap_serp_response(parsed_json)
    for key in ("result", "data", "response"):
        nested = value.get(key)
        if isinstance(nested, Mapping):
            unwrapped = unwrap_serp_response(nested)
            if unwrapped:
                return unwrapped
        parsed_nested = _parse_json_mapping(nested)
        if parsed_nested is not None:
            return unwrap_serp_response(parsed_nested)
    return value


def _first_sequence(response: Mapping[str, Any], keys: Sequence[str]) -> list[Mapping[str, Any]]:
    for key in keys:
        value = response.get(key)
        if isinstance(value, list):
            return [item for item in value if isinstance(item, Mapping)]
    return []


def _text(value: Any) -> str | None:
    if value is None:
        return None
    if isinstance(value, str):
        return value.strip() or None
    if isinstance(value, (int, float)):
        return str(value)
    return None


def _coerce_airport(value: Any) -> str | None:
    if isinstance(value, Mapping):
        return _text(value.get("id") or value.get("code") or value.get("name"))
    return _text(value)


def _coerce_airport_time(value: Any) -> str | None:
    if isinstance(value, Mapping):
        return _text(value.get("time"))
    return None


def _coerce_segments(value: Any) -> list[FlightSegment]:
    if not isinstance(value, list):
        return []
    segments: list[FlightSegment] = []
    for item in value:
        if not isinstance(item, Mapping):
            continue
        segments.append(
            FlightSegment(
                airline=_text(item.get("airline")),
                flight_number=_text(item.get("flight_number") or item.get("flight")),
                departure_airport=_coerce_airport(item.get("departure_airport")),
                arrival_airport=_coerce_airport(item.get("arrival_airport")),
                departure_time=_text(item.get("departure_time")) or _coerce_airport_time(item.get("departure_airport")),
                arrival_time=_text(item.get("arrival_time")) or _coerce_airport_time(item.get("arrival_airport")),
                duration=_text(item.get("duration")),
                **{k: v for k, v in item.items() if k not in {
                    "airline",
                    "flight_number",
                    "flight",
                    "departure_airport",
                    "arrival_airport",
                    "departure_time",
                    "arrival_time",
                    "duration",
                }},
            )
        )
    return segments


def _price(value: Any) -> str | None:
    if isinstance(value, Mapping):
        return _text(value.get("extracted_price") or value.get("price"))
    return _text(value)


def _carbon_emissions(value: Any) -> str | None:
    if isinstance(value, Mapping):
        return _text(value.get("this_flight") or value.get("value") or value.get("amount"))
    return _text(value)


def _first_segment_value(segments: list[FlightSegment], field: str) -> str | None:
    for segment in segments:
        value = getattr(segment, field)
        if value:
            return value
    return None


def _is_error_code(value: Any) -> bool:
    if value in (None, 0, "0", "success", "Success"):
        return False
    return True


def read_serp_error(response: Mapping[str, Any]) -> str | None:
    if _is_error_code(response.get("code")):
        message = _text(response.get("message") or response.get("msg") or response.get("error"))
        data_message = _text(response.get("data"))
        if data_message and _parse_json_mapping(data_message) is None:
            return data_message
        if message:
            return message

    response = unwrap_serp_response(response)
    for key in ("error", "message"):
        value = response.get(key)
        if isinstance(value, str) and value.strip():
            return value.strip()
    rest_item = response.get("rest_item")
    if isinstance(rest_item, Mapping):
        value = rest_item.get("error")
        if isinstance(value, str) and value.strip():
            return value.strip()
    return None


def clean_google_flights_response(response: Mapping[str, Any]) -> list[FlightItem]:
    response = unwrap_serp_response(response)
    best_flights = _first_sequence(response, ("best_flights", "bestFlights"))
    other_flights = _first_sequence(response, ("other_flights", "otherFlights", "flights_results", "results"))
    items: list[FlightItem] = []

    for rank, item in enumerate([*best_flights, *other_flights], start=1):
        segments = _coerce_segments(item.get("flights") or item.get("segments") or item.get("flight"))
        items.append(
            FlightItem(
                best=rank <= len(best_flights),
                airline=_text(item.get("airline") or item.get("airlines")) or _first_segment_value(segments, "airline"),
                price=_price(item.get("price")),
                total_duration=_text(item.get("total_duration") or item.get("duration")),
                stops=item.get("stops"),
                carbon_emissions=_carbon_emissions(item.get("carbon_emissions")),
                booking_token=_text(item.get("booking_token") or item.get("departure_token")),
                segments=segments,
                rank=rank,
                raw=dict(item),
            )
        )

    return items
