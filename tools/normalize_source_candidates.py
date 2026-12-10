"""Build source-pinned partial records from already collected static inventories.

No game logic is executed. A VERIFIED record here verifies only the identified
declaration and its explicitly stored static fields, not its dynamic effects.
"""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SUPPORTED = {
    "tpt": ("declaration-records.json", lambda c: True),
    "dd": ("state-records.json", lambda c: "initial_value" in c.get("data", {})
           or "label" in c.get("data", {})),
}


def normalize(game, root=ROOT):
    if game not in SUPPORTED:
        raise ValueError(f"Unsupported game: {game}")
    inventory = json.loads((root / "games" / game / "inventory.json").read_text(encoding="utf-8"))
    _filename, predicate = SUPPORTED[game]
    output = []
    for candidate in inventory["candidates"]:
        if not predicate(candidate):
            continue
        source = candidate["source"]
        data = candidate.get("data", {})
        if game == "tpt":
            fields = {
                "scope": "static_declaration_only",
                "static_fields": data,
                "dynamic_callbacks": candidate.get("dynamic", []),
                "runtime_effect_verified": False,
                "unlock_verified": False,
                "reset_verified": False,
                "cost_formula_verified": False,
            }
        else:
            fields = {
                **data,
                "scope": "initial_state_declaration_only" if "initial_value" in data
                        else "static_label_only",
                "runtime_effect_verified": False,
                "unlock_verified": False,
            }
        first, last = source["line"], source["end_line"]
        line_range = f"L{first}" if first == last else f"L{first}-L{last}"
        output.append({
            "id": candidate["id"],
            "game_id": game,
            "version_id": inventory["version_id"],
            "kind": candidate["kind"],
            "name": {"original": candidate["name"]},
            "status": "VERIFIED", "basis": "deployed_code", "observed_on": "2026-12-10",
            "evidence": [{
                "url": source["url"], "sha256": source["sha256"], "path": source["path"],
                "locator": f"{line_range} {candidate['id']}", "method": "source_review",
            }],
            "data": fields,
            "links": [],
        })
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game", choices=SUPPORTED.keys())
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    records = normalize(args.game)
    filename = SUPPORTED[args.game][0]
    path = ROOT / "games" / args.game / filename
    expected = json.dumps(records, ensure_ascii=False, indent=2) + "\n"
    if args.check:
        if path.read_text(encoding="utf-8") != expected:
            raise SystemExit(f"Snapshot mismatch: {path}")
    else:
        path.write_text(expected, encoding="utf-8")
    print(f"{args.game}: {len(records)} partial static declaration records")


if __name__ == "__main__":
    main()
