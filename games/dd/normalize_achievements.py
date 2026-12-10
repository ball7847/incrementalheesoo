"""Rebuild DodecaDragons static achievement requirement snapshots."""
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent


def build():
    inventory = json.loads((BASE / "inventory.json").read_text(encoding="utf-8"))
    result = []
    for item in inventory["candidates"]:
        data = item.get("data", {})
        if "requirement_constant" not in data:
            continue
        source = item["source"]
        result.append({
            "id": item["id"], "kind": "achievement", "game_id": "dd",
            "version_id": inventory["version_id"], "name": {"original": item["name"]},
            "status": "VERIFIED", "basis": "deployed_code", "observed_on": "2026-12-10",
            "evidence": [{"url": source["url"], "sha256": source["sha256"],
                          "path": source["path"],
                          "locator": f"L{source['line']} achievement category={data['category']} index={data['index']}",
                          "method": "source_review"}],
            "data": {**data, "scope": "static_requirement_constant_only",
                     "effect_verified": False, "requirement_semantics_verified": False},
            "links": [],
        })
    return result


if __name__ == "__main__":
    (BASE / "achievement-records.json").write_text(
        json.dumps(build(), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Normalized {len(build())} achievement requirement constants.")
