"""Generate Prestige Tree Rewritten's source-pinned static layer topology.

A branch arrow is a source field, not verified reset/inheritance semantics.
"""
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent


def build():
    inventory = json.loads((BASE / "inventory.json").read_text(encoding="utf-8"))
    candidates = [c for c in inventory["candidates"]
                  if c["kind"] == "prestige" and c["id"].startswith("tpt/layer/")
                  and c["id"].count("/") == 2]
    nodes, edges = [], []
    for c in candidates:
        name = c["id"].split("/")[2]
        data, src = c["data"], c["source"]
        nodes.append({
            "id": name, "name": c["name"], "row": data.get("row"),
            "category": data.get("type"), "base_resource": data.get("baseResource"),
            "resource": data.get("resource"), "requires_static": data.get("requires"),
            "evidence": {"url": src["url"], "sha256": src["sha256"],
                         "path": src["path"], "line": src["line"]},
            "dynamic_properties": c.get("dynamic", []),
        })
        for kind, key in (("branch", "branches"), ("unlock_order", "increaseUnlockOrder")):
            for item in data.get(key, []):
                target = item[0] if isinstance(item, list) else item
                edges.append({"from": name, "to": target, "type": kind,
                              "qualifier": item[1:] if isinstance(item, list) else [],
                              "source_field": key})
    return {
        "game_id": "tpt", "version_id": inventory["version_id"],
        "scope": "static_topology_only", "verified_gameplay_reset_semantics": False,
        "nodes": nodes, "edges": edges,
    }


if __name__ == "__main__":
    data = build()
    (BASE / "layer-topology.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Prestige layers: {len(data['nodes'])}, declared topology links: {len(data['edges'])}")
