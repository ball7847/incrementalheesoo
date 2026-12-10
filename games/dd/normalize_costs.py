"""Rebuild cost-records.json from DD's original source-indexed static cost inventory."""
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent


def build():
    inventory = json.loads((BASE / "inventory.json").read_text(encoding="utf-8"))
    output = []
    for item in inventory["candidates"]:
        data = item.get("data", {})
        if "cost_constant" not in data:
            continue
        source = item["source"]
        output.append({
            "id": item["id"], "kind": "upgrade", "game_id": "dd",
            "version_id": inventory["version_id"], "name": {"original": item["name"]},
            "status": "VERIFIED", "basis": "deployed_code", "observed_on": "2026-12-10",
            "evidence": [{"url": source["url"], "sha256": source["sha256"],
                          "path": source["path"],
                          "locator": f"L{source['line']} {data['array']}[{data['index']}]",
                          "method": "source_review"}],
            "data": {**data, "scope": "static_constant_only", "effect_verified": False,
                     "unlock_verified": False, "cost_formula_verified": False},
            "links": [],
        })
    return output


if __name__ == "__main__":
    (BASE / "cost-records.json").write_text(
        json.dumps(build(), ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"Normalized {len(build())} static DD cost constants.")
