from talordata_google_flights_serp.settings import DEFAULT_SERP_ENDPOINT, TalorDataSerpSettings


def test_settings_use_talordata_env_prefix(monkeypatch) -> None:
    monkeypatch.setenv("TALORDATA_SERP_API_TOKEN", "token")
    settings = TalorDataSerpSettings()

    assert settings.serp_endpoint == DEFAULT_SERP_ENDPOINT
    assert settings.serp_api_token == "token"
