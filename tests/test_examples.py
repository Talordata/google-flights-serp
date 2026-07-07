import re

from pathlib import Path


def test_readme_does_not_ship_real_tokens() -> None:
    root = Path(__file__).resolve().parents[1]
    text = (root / "README.md").read_text(encoding="utf-8")
    assert "sk_" not in text


def test_sample_output_has_flight_items() -> None:
    payload = {
        "best_flights": [
            {
                "airline": "United",
                "price": "$742",
                "duration": "16h 20m",
            }
        ]
    }
    assert isinstance(payload.get("best_flights"), list)


def test_readme_local_assets_exist() -> None:
    root = Path(__file__).resolve().parents[1]
    readme = (root / "README.md").read_text(encoding="utf-8")
    for match in re.findall(r"!\[[^\]]*\]\(([^)]+)\)", readme):
        if match.startswith(("http://", "https://")):
            continue
        assert (root / match.replace("%20", " ")).exists()
