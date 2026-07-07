import csv
import json

from pathlib import Path

from talordata_google_flights_serp.models import FlightItem, FlightSegment


CSV_FIELDS = [
    "best",
    "airline",
    "price",
    "total_duration",
    "stops",
    "carbon_emissions",
    "departure_airport",
    "arrival_airport",
    "departure_time",
    "arrival_time",
    "flight_numbers",
    "segments",
    "booking_token",
    "rank",
]


def _join(values: list[str]) -> str:
    return " | ".join(value for value in values if value)


def _route_point(airport: str | None, time: str | None) -> str:
    return " ".join(value for value in (airport, time) if value)


def _segment_label(segment: FlightSegment) -> str:
    route = f"{_route_point(segment.departure_airport, segment.departure_time)} -> {_route_point(segment.arrival_airport, segment.arrival_time)}"
    if segment.flight_number:
        return f"{segment.flight_number}: {route}"
    return route


def _flatten_item(item: FlightItem) -> dict[str, object]:
    segments = item.segments
    first_segment = segments[0] if segments else None
    last_segment = segments[-1] if segments else None
    return {
        "best": item.best,
        "airline": item.airline,
        "price": item.price,
        "total_duration": item.total_duration,
        "stops": item.stops,
        "carbon_emissions": item.carbon_emissions,
        "departure_airport": first_segment.departure_airport if first_segment else None,
        "arrival_airport": last_segment.arrival_airport if last_segment else None,
        "departure_time": first_segment.departure_time if first_segment else None,
        "arrival_time": last_segment.arrival_time if last_segment else None,
        "flight_numbers": _join([segment.flight_number or "" for segment in segments]),
        "segments": _join([_segment_label(segment) for segment in segments]),
        "booking_token": item.booking_token,
        "rank": item.rank,
    }


def write_items_csv(path: Path, items: list[FlightItem]) -> None:
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=CSV_FIELDS)
        writer.writeheader()
        for item in items:
            writer.writerow(_flatten_item(item))


def write_items_json(path: Path, items: list[FlightItem]) -> None:
    payload = [item.model_dump(mode="json") for item in items]
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
