"""Conservative audit for game-design data, separate from content coverage.

No automatic balance-model export is permitted without explicit simulation-ready
metadata. Having source evidence or a sample-tested formula is not enough.
"""
import argparse
from collections import Counter
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GAMES = ("ce", "tpt", "dd", "shark", "imr", "ad")
MANIFESTS = (
    "records.json", "formulas.json", "cost-records.json",
    "achievement-records.json", "declaration-records.json", "state-records.json",
    "purchase-records.json",
)


def classify(record):
    data = record.get("data", {})
    scope = data.get("scope", "")
    if scope in ("static_constant_only", "static_requirement_constant_only",
                 "static_declaration_only", "initial_state_declaration_only",
                 "static_label_only"):
        return "pinned_static_only"
    if scope == "fresh_state_cost_function_sample":
        return "runtime_cost_sample_unvalidated_for_purchase"
    if scope == "runtime_registry_cost_snapshot":
        if not data.get("finite_source_value", False):
            return "nonfinite_runtime_cost"
        return "finite_runtime_cost_unvalidated_for_purchase"
    if record.get("kind") == "formula" and data.get("verification"):
        return "formula_with_test_evidence"
    return "other_partial"


def automatic_balance_eligible(record):
    data = record.get("data", {})
    return (
        record.get("status") == "VERIFIED"
        and data.get("numeric_simulation_ready") is True
        and data.get("runtime_effect_verified") is True
        and data.get("unlock_verified") is True
    )


def analyze(root=ROOT):
    result = {}
    for game in GAMES:
        files = []
        entries = []
        for filename in MANIFESTS:
            path = root / "games" / game / filename
            if path.is_file():
                values = json.loads(path.read_text(encoding="utf-8"))
                files.append(path.relative_to(root).as_posix())
                entries.extend(values)
        keys = [(item["version_id"], item["id"]) for item in entries]
        if len(set(keys)) != len(keys):
            raise ValueError(f"{game}: duplicate record identity across manifests")
        categories = Counter(map(classify, entries))
        result[game] = {
            "records": len(entries),
            "record_manifest_files": files,
            "categories": dict(sorted(categories.items())),
            "automatic_balance_eligible": sum(map(automatic_balance_eligible, entries)),
            "population_complete": False,
        }
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    result = analyze()
    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        for game, summary in result.items():
            print(f"{game}: {summary['records']} records, "
                  f"{summary['automatic_balance_eligible']} auto-balance eligible, "
                  f"{summary['categories']}")
        print("Sample-tested formulas may be useful for manual design; zero automatic eligibility is not zero research value.")


if __name__ == "__main__":
    main()
