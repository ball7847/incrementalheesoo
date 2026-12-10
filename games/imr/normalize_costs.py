"""Rebuild fixed IMR Decimal cost snapshots from pinned runtime inventory.

Only already evaluated Decimal registry fields are copied. Function-valued
costs are excluded because they require stateful invocation.
"""
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent


def build():
    inventory = json.loads((BASE / "inventory.json").read_text(encoding="utf-8"))
    output = []
    for candidate in inventory["candidates"]:
        fields = candidate.get("fields", {})
        value = fields.get("cost")
        if not isinstance(value, dict) or value.get("type") != "decimal":
            continue
        output.append({
            "id": candidate["id"], "game_id": "imr",
            "version_id": candidate["version_id"], "kind": candidate["kind"],
            "name": candidate["name"], "status": "VERIFIED", "basis": "runtime",
            "observed_on": "2026-12-10", "evidence": candidate["evidence"],
            "data": {
                "scope": "runtime_registry_cost_snapshot",
                "cost_decimal": value["value"],
                "cost_value_class": "nonfinite_engine_output" if "Infinity" in value["value"]
                                    else "layered_exponent" if "ee" in value["value"].lower()
                                    else "standard_numeric",
                "finite_source_value": "Infinity" not in value["value"],
                "numeric_simulation_ready": False,
                "registry_symbol": candidate["symbol"],
                "source_fields": fields,
                "effect_verified": False, "dynamic_cost_formula_verified": False,
                "unlock_verified": False, "reset_verified": False,
            }, "links": [],
        })
    return output


if __name__ == "__main__":
    records = build()
    (BASE / "cost-records.json").write_text(
        json.dumps(records, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Normalized {len(records)} pinned IMR runtime cost snapshots.")
