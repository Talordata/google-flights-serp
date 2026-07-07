from talordata_google_flights_serp.cleaner import clean_google_flights_response, read_serp_error


def test_cleaner_reads_best_and_other_flights() -> None:
    items = clean_google_flights_response(
        {
            "best_flights": [
                {
                    "airline": "TalorData Air",
                    "price": "$320",
                    "total_duration": "5 hr 45 min",
                    "stops": 0,
                    "flights": [
                        {
                            "airline": "TalorData Air",
                            "flight_number": "TA101",
                            "departure_airport": {"name": "New York"},
                            "arrival_airport": {"name": "Los Angeles"},
                        }
                    ],
                }
            ],
            "other_flights": [{"airline": "Example Air", "price": "$355"}],
        }
    )

    assert len(items) == 2
    assert items[0].best is True
    assert items[0].airline == "TalorData Air"
    assert items[0].segments[0].flight_number == "TA101"
    assert items[1].best is False


def test_cleaner_reads_talordata_flight_segments() -> None:
    items = clean_google_flights_response(
        {
            "best_flights": [
                {
                    "flight": [
                        {
                            "airline": "United",
                            "flight_number": "UA862",
                            "departure_airport": {
                                "id": "HKG",
                                "name": "Hong Kong International Airport",
                                "time": "2026-7-10 11:45",
                            },
                            "arrival_airport": {
                                "id": "SFO",
                                "name": "San Francisco International Airport",
                                "time": "2026-7-10 9:50",
                            },
                        }
                    ]
                }
            ]
        }
    )

    assert items[0].airline == "United"
    assert items[0].segments[0].flight_number == "UA862"
    assert items[0].segments[0].departure_airport == "HKG"
    assert items[0].segments[0].departure_time == "2026-7-10 11:45"
    assert items[0].segments[0].arrival_airport == "SFO"
    assert items[0].segments[0].arrival_time == "2026-7-10 9:50"


def test_read_serp_error_reads_rest_item_error() -> None:
    assert read_serp_error({"rest_item": {"error": "No flights found"}}) == "No flights found"


def test_read_serp_error_reads_talordata_envelope_data_message() -> None:
    response = {"code": 400, "data": "Not supported for this region"}

    assert read_serp_error(response) == "Not supported for this region"
