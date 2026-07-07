import pytest

import httpx

from talordata_google_flights_serp.client import SerpClient, SerpClientConfig


@pytest.mark.anyio
async def test_client_posts_form_encoded_payload() -> None:
    async def handler(request: httpx.Request) -> httpx.Response:
        body = (await request.aread()).decode()
        assert request.headers["authorization"] == "Bearer token"
        assert "engine=google_flights" in body
        assert "departure_id=JFK" in body
        return httpx.Response(200, json={"best_flights": [{"airline": "TalorData Air"}]})

    client = SerpClient(
        SerpClientConfig(endpoint="https://example.test/serp", api_token="token"),
        transport=httpx.MockTransport(handler),
    )

    response = await client.fetch_google_flights(
        {"departure_id": "JFK", "arrival_id": "LAX", "outbound_date": "2026-08-01"}
    )

    assert response["best_flights"][0]["airline"] == "TalorData Air"
