import asyncio
import json

from pathlib import Path

import click

from talordata_google_flights_serp.cleaner import clean_google_flights_response, read_serp_error
from talordata_google_flights_serp.client import SerpClient, SerpClientConfig
from talordata_google_flights_serp.exporter import write_items_csv, write_items_json
from talordata_google_flights_serp.settings import talordata_serp_settings


def _add_param(params: dict[str, object], key: str, value: object | None) -> None:
    if value is not None and str(value).strip():
        params[key] = value


@click.command()
@click.option("--query", "-q", default=None, help="Optional Google Flights search text.")
@click.option("--departure-id", required=True, help="Departure airport, city, or Google Flights location ID.")
@click.option("--arrival-id", required=True, help="Arrival airport, city, or Google Flights location ID.")
@click.option("--outbound-date", required=True, help="Outbound date in YYYY-MM-DD format.")
@click.option("--return-date", default=None, help="Return date in YYYY-MM-DD format.")
@click.option("--currency", default="USD", show_default=True, help="Currency code, for example USD.")
@click.option("--hl", default="en", show_default=True, help="Google language code.")
@click.option("--gl", default="us", show_default=True, help="Google country code.")
@click.option("--type", "trip_type", default=None, help="Google Flights trip type.")
@click.option("--travel-class", default=None, help="Google Flights travel class.")
@click.option("--adults", type=int, default=None)
@click.option("--children", type=int, default=None)
@click.option("--infants-in-seat", type=int, default=None)
@click.option("--infants-on-lap", type=int, default=None)
@click.option("--stops", default=None)
@click.option("--bags", type=int, default=None)
@click.option("--max-price", type=int, default=None)
@click.option("--sort-by", default=None)
@click.option("--deep-search", type=bool, default=None)
@click.option("--output", default="flights.json", show_default=True)
@click.option("--format", "output_format", default="json", show_default=True, type=click.Choice(["json", "csv"]))
@click.option("--endpoint", default=None, help="TalorData SERP upstream endpoint.")
@click.option("--token", default=None, help="TalorData SERP API token.")
@click.option("--debug-response", default=None, help="Write the raw TalorData SERP response to a JSON file.")
def main(
    query: str | None,
    departure_id: str,
    arrival_id: str,
    outbound_date: str,
    return_date: str | None,
    currency: str,
    hl: str,
    gl: str,
    trip_type: str | None,
    travel_class: str | None,
    adults: int | None,
    children: int | None,
    infants_in_seat: int | None,
    infants_on_lap: int | None,
    stops: str | None,
    bags: int | None,
    max_price: int | None,
    sort_by: str | None,
    deep_search: bool | None,
    output: str,
    output_format: str,
    endpoint: str | None,
    token: str | None,
    debug_response: str | None,
) -> None:
    api_token = token or talordata_serp_settings.serp_api_token
    if not api_token:
        raise click.ClickException("Missing TalorData SERP token. Set TALORDATA_SERP_API_TOKEN or pass --token.")

    params: dict[str, object] = {
        "departure_id": departure_id,
        "arrival_id": arrival_id,
        "outbound_date": outbound_date,
        "currency": currency,
        "hl": hl,
        "gl": gl,
    }
    _add_param(params, "q", query)
    _add_param(params, "return_date", return_date)
    _add_param(params, "type", trip_type)
    _add_param(params, "travel_class", travel_class)
    _add_param(params, "adults", adults)
    _add_param(params, "children", children)
    _add_param(params, "infants_in_seat", infants_in_seat)
    _add_param(params, "infants_on_lap", infants_on_lap)
    _add_param(params, "stops", stops)
    _add_param(params, "bags", bags)
    _add_param(params, "max_price", max_price)
    _add_param(params, "sort_by", sort_by)
    _add_param(params, "deep_search", deep_search)

    client = SerpClient(
        SerpClientConfig(
            endpoint=endpoint or talordata_serp_settings.serp_endpoint,
            api_token=api_token,
            timeout_seconds=talordata_serp_settings.serp_timeout_seconds,
        )
    )
    response = asyncio.run(client.fetch_google_flights(params))
    if debug_response:
        Path(debug_response).write_text(json.dumps(response, ensure_ascii=False, indent=2), encoding="utf-8")
    items = clean_google_flights_response(response)
    if not items and (message := read_serp_error(response)):
        raise click.ClickException(message)

    output_path = Path(output)
    if output_format == "csv":
        write_items_csv(output_path, items)
    else:
        write_items_json(output_path, items)
    click.echo(f"Wrote {len(items)} flights to {output_path}")


if __name__ == "__main__":
    main()
