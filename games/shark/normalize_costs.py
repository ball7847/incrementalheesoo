"""Normalize 23 pinned Shark SHARK_UPGRADES cost function probes.

These are fresh-state observations, not confirmed final purchase prices.
"""
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent


def build():
    originals = [
        json.loads((BASE / filename).read_text(encoding="utf-8"))
        for filename in ("upgrade-cost-samples.json", "extended-cost-samples.json")
    ]
    result = []
    for sample in (row for origin in originals for row in origin["records"]):
        result.append({
            "id": sample["id"], "game_id": "shark",
            "version_id": sample["version_id"], "kind": sample.get("kind", "upgrade"),
            "name": {"original": sample["name"]},
            "status": "VERIFIED", "basis": "runtime", "observed_on": "2026-12-10",
            "evidence": [sample["source"]],
            "data": {
                "scope": "fresh_state_cost_function_sample",
                "evaluation_arg": "level E(0), E(1), E(2)",
                "sampled_cost_levels": [
                    {"level": row["level"], "engine_value": row["value"]}
                    for row in sample["observations"]
                ],
                "number_engine": "pinned deployed break_eternity.js",
                "numeric_simulation_ready": False,
                "purchase_rule_verified": False, "effect_verified": False,
                "runtime_effect_verified": False, "unlock_verified": False,
            }, "links": [],
        })
    return result


if __name__ == "__main__":
    rows = build()
    (BASE / "cost-records.json").write_text(
        json.dumps(rows, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Normalized {len(rows)} Shark upgrade-cost level samples.")
