from pydantic import BaseModel, ConfigDict, Field


class FlightSegment(BaseModel):
    model_config = ConfigDict(extra="allow")

    airline: str | None = None
    flight_number: str | None = None
    departure_airport: str | None = None
    arrival_airport: str | None = None
    departure_time: str | None = None
    arrival_time: str | None = None
    duration: str | None = None


class FlightItem(BaseModel):
    model_config = ConfigDict(extra="forbid")

    best: bool = False
    airline: str | None = None
    price: str | None = None
    total_duration: str | None = None
    stops: int | str | None = None
    carbon_emissions: str | None = None
    booking_token: str | None = None
    segments: list[FlightSegment] = Field(default_factory=list)
    rank: int | None = None
    raw: dict
