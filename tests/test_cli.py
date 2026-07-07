from click.testing import CliRunner

from talordata_google_flights_serp.__main__ import main


def test_cli_requires_token() -> None:
    runner = CliRunner()
    result = runner.invoke(
        main,
        [
            "--departure-id",
            "JFK",
            "--arrival-id",
            "LAX",
            "--outbound-date",
            "2026-08-01",
        ],
        env={"TALORDATA_SERP_API_TOKEN": ""},
    )

    assert result.exit_code != 0
    assert "Missing TalorData SERP token" in result.output
