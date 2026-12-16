"""Validate the current capability catalog without conflating research and product readiness."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "docs" / "current-capabilities.json"
VALID = {"implemented", "partial", "research", "not_supported"}

def validate():
    data = json.loads(CATALOG.read_text(encoding="utf-8"))
    assert data["schema_version"] == 1
    seen = set()
    for item in data["features"]:
        ident = item["id"]
        assert ident not in seen and ident, ident
        seen.add(ident)
        assert item["status"] in VALID, ident
        assert type(item["source_game_verified"]) is bool, ident
        assert item["status"] != "not_supported" or not item["code"], ident
        for key in ("code", "tests"):
            for name in item[key]:
                assert ".." not in Path(name).parts and not Path(name).is_absolute(), name
                assert (ROOT / name).is_file(), f"{ident}: missing {name}"
        assert not item["source_game_verified"], "Source-game certification requires separate review"

if __name__ == "__main__":
    validate()
    print("Capability catalog valid")
