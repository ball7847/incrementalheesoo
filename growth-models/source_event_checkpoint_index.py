"""Audit a small explicitly curated set of source-native checkpoint observations.

Source files are Git blob SHA-pinned; no wall/game clock conversion occurs.
"""
from decimal import Decimal, InvalidOperation
from pathlib import Path
import argparse
import hashlib
import json

ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / "growth-models/source-event-checkpoints.json"


def _git_blob_sha(raw):
    header = b"blob " + str(len(raw)).encode("ascii") + b"\0"
    return hashlib.sha1(header + raw).hexdigest()


def _lookup(document, path):
    value = document
    for part in path:
        if isinstance(part, str) and isinstance(value, dict) and part in value:
            value = value[part]
        elif isinstance(part, int) and not isinstance(part, bool) and isinstance(value, list) and 0 <= part < len(value):
            value = value[part]
        else:
            raise ValueError("Missing source field: " + repr(path))
    return value


def validate_checkpoint_catalog(catalog, root=ROOT):
    if not isinstance(catalog, dict) or set(catalog) != {
        "schema", "scope", "source_games", "events",
        "original_full_game_parity_verified", "automatic_balance_ready",
        "human_28day_shark_runtime_inferred"
    }:
        raise ValueError("Invalid checkpoint catalog fields")
    if catalog["schema"] != "source_pinned_representative_progression_v1":
        raise ValueError("Unknown checkpoint catalog schema")
    if any(catalog[k] is not False for k in (
        "original_full_game_parity_verified", "automatic_balance_ready",
        "human_28day_shark_runtime_inferred"
    )):
        raise ValueError("Evidence cannot certify full games or wall-time parity")
    games = catalog["source_games"]
    if set(games) != {"ad", "ce", "dd", "imr", "shark", "tpt"}:
        raise ValueError("Exactly the six researched games required")
    loaded = {}
    for game, source in games.items():
        if set(source) != {"file", "sha", "clock_key", "clock_value", "axis"}:
            raise ValueError("Invalid source metadata")
        name = source["file"]
        if not isinstance(name, str) or not name.startswith("games/" + game + "/") or (
            ".." in Path(name).parts
        ) or not name.endswith(".json"):
            raise ValueError("Invalid source-local path")
        raw = (root / name).read_bytes()
        if _git_blob_sha(raw) != source["sha"]:
            raise ValueError("Source blob SHA differs for " + game)
        data = json.loads(raw, parse_float=Decimal, parse_int=Decimal)
        if data[source["clock_key"]] != source["clock_value"]:
            raise ValueError("Original source time-axis evidence changed: " + game)
        if not isinstance(source["axis"], str) or not source["axis"]:
            raise ValueError("Explicit source-specific time axis required")
        loaded[game] = data
    observations, ids = [], set()
    for row in catalog["events"]:
        if set(row) != {"game", "id", "path", "expected_value", "value_unit",
                        "time_origin", "description"}:
            raise ValueError("Invalid event fields")
        if row["game"] not in games or row["id"] in ids:
            raise ValueError("Unknown game or duplicated event")
        ids.add(row["id"])
        if row["value_unit"] not in ("game_seconds", "count_not_timestamp"):
            raise ValueError("Unsupported observation unit")
        if row["value_unit"] == "count_not_timestamp" and row["time_origin"] is not None:
            raise ValueError("Count is not a time")
        if row["value_unit"] == "game_seconds" and row["time_origin"] not in (
            "fresh_start", "since_first_reset"
        ):
            raise ValueError("Game event time origin required")
        actual = _lookup(loaded[row["game"]], row["path"])
        if isinstance(actual, bool) or not isinstance(actual, (Decimal, int, float, str)):
            raise ValueError("Event observation is not numeric")
        try:
            number, expected = Decimal(str(actual)), Decimal(row["expected_value"])
        except (ValueError, InvalidOperation, TypeError) as exc:
            raise ValueError("Nondecimal source value") from exc
        if not number.is_finite() or number != expected:
            raise ValueError("Source observation changed: " + row["id"])
        observations.append({
            "id": row["id"], "game": row["game"], "source_file": games[row["game"]]["file"],
            "source_blob_sha": games[row["game"]]["sha"],
            "time_axis": games[row["game"]]["axis"], "time_origin": row["time_origin"],
            "observed_value": str(number), "value_unit": row["value_unit"],
            "exact_event_timestamp_known": row["value_unit"] == "game_seconds",
            "description": row["description"],
        })
    return {
        "status": "source_pinned_representative_checkpoint_catalog",
        "source_game_count": len(games), "observation_count": len(observations),
        "observations": observations, "independent_full_game_certification": False,
        "automatic_balance_ready": False,
        "source_clock_conversion_performed": False,
        "caveat": "Limited native-source observations only. Game-seconds refer to "
                  "their specific source fixture and policy, never a common real-time "
                  "scale; AD first purchase is a count without a measured timestamp.",
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--index", type=Path, default=INDEX)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args(argv)
    result = validate_checkpoint_catalog(json.loads(args.index.read_text(encoding="utf-8")))
    if not args.check:
        print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
