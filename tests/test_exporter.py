import csv

from talordata_google_flights_serp.exporter import write_items_csv
from talordata_google_flights_serp.models import FlightItem, FlightSegment


def test_write_items_csv_includes_flattened_segments(tmp_path) -> None:
    output = tmp_path / "flights.csv"
    items = [
        FlightItem(
            best=True,
            airline="United",
            price="$740",
            total_duration="17 hr 5 min",
            stops=1,
            carbon_emissions="629000",
            booking_token="abc123",
            rank=1,
            segments=[
                FlightSegment(
                    airline="United",
                    flight_number="UA862",
                    departure_airport="HKG",
                    arrival_airport="SFO",
                    departure_time="2026-7-10 11:45",
                    arrival_time="2026-7-10 9:50",
                ),
                FlightSegment(
                    airline="United",
                    flight_number="UA2449",
                    departure_airport="SFO",
                    arrival_airport="LAS",
                    departure_time="2026-7-10 12:00",
                    arrival_time="2026-7-10 13:50",
                ),
            ],
            raw={},
        )
    ]

    write_items_csv(output, items)

    row = next(csv.DictReader(output.open(encoding="utf-8")))
    assert row["departure_airport"] == "HKG"
    assert row["arrival_airport"] == "LAS"
    assert row["departure_time"] == "2026-7-10 11:45"
    assert row["arrival_time"] == "2026-7-10 13:50"
    assert row["flight_numbers"] == "UA862 | UA2449"
    assert row["segments"] == "UA862: HKG 2026-7-10 11:45 -> SFO 2026-7-10 9:50 | UA2449: SFO 2026-7-10 12:00 -> LAS 2026-7-10 13:50"
