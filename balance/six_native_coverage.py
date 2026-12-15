"""Source mining coverage and graph audit for all six supplied real games.

Source-VERIFIED means an original record has evidence, NOT that the generic
economic simulator can execute it. Coverage accounting never upgrades a
mined source record to gameplay parity or an actionable balance candidate.
"""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GAME_IDS = ("ce", "tpt", "dd", "shark", "imr", "ad")
_EXPECTED_MINED_RECORDS = {
    "ce": 187, "tpt": 12, "dd": 13, "shark": 7, "imr": 7, "ad": 21,
}
_REFERENCED_SCOPED_GATE_PATHS = {
    "ce": ["games/ce/cpu-base-purchase-order-samples.json",
           "growth-models/ce_original_shop_policy_analysis.py"],
    "tpt": ["balance/examples/tpt-p11-source-cache-buy-now.json",
            "growth-models/tpt_to_balance_observations.py"],
}


def audit_six_native_game_mining(*, root=ROOT):
    """Verify all 247 mined record identities and 170 internal dependency links.

    Original deploy byte SHA-256 values are NOT re-fetched by this command;
    separate game-specific original runtime CI is needed. This gate gives a
    concrete inventory and points out what is NOT in the generic model.
    """
    base = Path(root)
    games = []
    all_records = []
    global_counts = Counter()
    global_links = 0
    for game_id in GAME_IDS:
        path = base / f"games/{game_id}/records.json"
        source = path.read_bytes()
        items = json.loads(source)
        if not isinstance(items, list) or len(items) != _EXPECTED_MINED_RECORDS[game_id]:
            raise ValueError(f"Mined inventory count mismatch: {game_id}")
        known = set()
        count = Counter()
        evidence_methods = Counter()
        edges = []
        for item in items:
            ident = item.get("id")
            if (not isinstance(ident, str) or not ident.startswith(game_id + "/")
                    or ident in known or item.get("game_id") != game_id
                    or item.get("status") != "VERIFIED"
                    or not isinstance(item.get("version_id"), str)
                    or not item.get("version_id")
                    or not isinstance(item.get("kind"), str)
                    or not item.get("kind")):
                raise ValueError(f"Invalid, unverified or duplicated mined source record: {game_id}")
            known.add(ident)
            evidence = item.get("evidence")
            if not isinstance(evidence, list) or not evidence:
                raise ValueError(f"Missing source provenance: {ident}")
            for source_ref in evidence:
                if (not isinstance(source_ref, dict)
                        or not source_ref.get("method")
                        or not source_ref.get("path")
                        or not source_ref.get("locator")):
                    raise ValueError(f"Incomplete source provenance: {ident}")
                evidence_methods[source_ref["method"]] += 1
            count[item["kind"]] += 1
            all_records.append({
                "game_id": game_id,
                "source_id": ident,
                "kind": item["kind"],
                "version_id": item["version_id"],
                "record_status": "original_source_evidence_recorded",
                "generic_simulator_status": "not_certified_as_full_original_rule",
                "original_source_refs": evidence,
                "source_referenced_record_ids": [
                    link["target_id"] for link in item.get("links", [])],
            })
        for item in items:
            for link in item.get("links", []):
                if (not isinstance(link, dict)
                        or not isinstance(link.get("relation"), str)
                        or not link["relation"]
                        or link.get("target_id") not in known):
                    raise ValueError(f"Unresolved mined source dependency in {game_id}: {item['id']}")
                edges.append({
                    "source_id": item["id"], "relation": link["relation"],
                    "target_id": link["target_id"],
                })
        witness_paths = _REFERENCED_SCOPED_GATE_PATHS.get(game_id, [])
        for witness in witness_paths:
            if not (base / witness).is_file():
                raise ValueError(f"Missing partial original-game gate witness: {witness}")
        games.append({
            "game_id": game_id,
            "record_count": len(items),
            "source_evidence_record_count": len(known),
            "mined_record_sha256": sha256(source).hexdigest(),
            "kind_counts": dict(sorted(count.items())),
            "evidence_method_counts": dict(sorted(evidence_methods.items())),
            "resolved_dependency_link_count": len(edges),
            "unresolved_dependency_link_count": 0,
            "dependencies": edges,
            "existing_scoped_gate_witness_paths": witness_paths,
            "full_game_original_parity_certified": False,
            "automatic_balance_eligible": False,
        })
        global_counts.update(count)
        global_links += len(edges)
    if sum(row["record_count"] for row in games) != 247 or global_links != 170:
        raise ValueError("Six-game original source inventory/link totals changed")
    return {
        "status": "all_six_original_mining_inventories_accounted_for",
        "game_count": len(games),
        "source_record_count": len(all_records),
        "verified_source_record_count": len(all_records),
        "resolved_source_dependency_count": global_links,
        "unresolved_source_dependency_count": 0,
        "kind_counts": dict(sorted(global_counts.items())),
        "games": games,
        "source_records": all_records,
        "full_original_game_parity_count": 0,
        "automatically_balance_eligible_game_count": 0,
        "external_original_source_bytes_verified_in_this_audit": False,
        "original_runtime_reexecuted_in_this_audit": False,
        "caveat": (
            "These are mined SOURCE inventories and provenance edges, not "
            "247 executable economic actions, not whole-game simulation parity, "
            "and not original-game balance recommendations."
        ),
    }


def main(argv=None):
    """Inspect the source-mining inventory without pretending to simulate it."""
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    report = audit_six_native_game_mining(root=args.root)
    payload = json.dumps(report, indent=2, ensure_ascii=False) + "\n"
    if args.output:
        args.output.write_text(payload, encoding="utf-8")
    else:
        print(payload, end="")


if __name__ == "__main__":
    main()
