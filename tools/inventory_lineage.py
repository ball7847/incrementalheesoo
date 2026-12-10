"""Read-only content inventory audit; never equate identified candidates with verified content."""
import argparse
from collections import Counter
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GAMES = ("ce", "tpt", "dd", "shark", "imr", "ad")


def summarize(inventory, records):
    candidates = inventory["candidates"]
    candidate_ids = [item.get("id") for item in candidates]
    record_ids = [item["id"] for item in records]
    candidate_set = set(candidate_ids)
    record_set = set(record_ids)
    exact = candidate_set & record_set
    candidate_by_kind = Counter(item.get("kind", "unknown") for item in candidates)
    record_by_kind = Counter(item["kind"] for item in records)
    # An exact ID match is a join-key observation, NOT proof of validated content.
    return {
        "identified_candidates": len(candidates),
        "normalized_records": len(records),
        "candidate_kinds": dict(sorted(candidate_by_kind.items())),
        "record_kinds": dict(sorted(record_by_kind.items())),
        "exact_id_matches": len(exact),
        "candidate_ids_without_exact_record_match": len(candidate_set - record_set),
        "record_ids_without_exact_candidate_match": len(record_set - candidate_set),
        "duplicate_candidate_ids": len(candidate_ids) - len(candidate_set),
        "duplicate_record_ids": len(record_ids) - len(record_set),
        "full_population_known": inventory.get("coverage_complete") is True
        and isinstance(inventory.get("total_content"), int),
        "content_completion_rate": None,
        "warning": "ID correspondence does not establish verified effects; different namespaces require an explicit provenance crosswalk.",
    }


def audit(root=ROOT):
    result = {}
    for game in GAMES:
        base = root / "games" / game
        inventory = json.loads((base / "inventory.json").read_text(encoding="utf-8"))
        records = json.loads((base / "records.json").read_text(encoding="utf-8"))
        for extra in ("formulas.json", "cost-records.json", "achievement-records.json"):
            supplemental = base / extra
            if supplemental.is_file():
                records.extend(json.loads(supplemental.read_text(encoding="utf-8")))
        result[game] = summarize(inventory, records)
    return result


def main():
    parser = argparse.ArgumentParser(description="Six-game candidate/record lineage audit")
    parser.add_argument("--json", action="store_true", help="output machine-readable JSON")
    args = parser.parse_args()
    data = audit()
    if args.json:
        print(json.dumps(data, ensure_ascii=False, indent=2))
        return
    print("game | candidates | records | exact id joins | unjoined candidates | completion")
    for name, summary in data.items():
        print(f"{name} | {summary['identified_candidates']} | {summary['normalized_records']} | "
              f"{summary['exact_id_matches']} | {summary['candidate_ids_without_exact_record_match']} | unknown")
    print("ID joins and counts are NOT coverage or verified-effect percentages.")


if __name__ == "__main__":
    main()
