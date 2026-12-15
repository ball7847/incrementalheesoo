"""Evidence-preserving P1 mechanism matrix for six source inventories.

This audits what has actually been recorded, not which mechanics exist in games.
Do not equate kind-labelled source records with executable generic rules.
"""
from collections import Counter
import json
from pathlib import Path

from .six_native_coverage import GAME_IDS, ROOT, audit_six_native_game_mining

MECHANISMS = {
    "automation": {"automation"},
    "layer_or_prestige": {"prestige"},
    "milestone": {"milestone"},
    "unlock": {"unlock"},
    "time_offline": {"time"},
}
GAP = "not_explicitly_recorded_in_current_inventory"


def build_system_matrix(*, root=ROOT):
    base = Path(root)
    # Reuse source identity, provenance and dependency completeness validation.
    inventory = audit_six_native_game_mining(root=base)
    results = []
    for game in GAME_IDS:
        rows = json.loads((base / "games" / game / "records.json").read_text(encoding="utf-8"))
        mechanisms = {}
        for mechanism, kinds in MECHANISMS.items():
            matches = [row for row in rows if row["kind"] in kinds]
            mechanisms[mechanism] = {
                "inventory_status": "source_records_present" if matches else GAP,
                "source_record_count": len(matches),
                "records": [{
                    "source_id": row["id"],
                    "kind": row["kind"],
                    "version_id": row["version_id"],
                    "source_evidence": row["evidence"],
                    "dependency_links": row.get("links", []),
                    # Keep original properties for manual rule extraction;
                    # these are NOT normalized simulator semantics.
                    "source_data": row.get("data", {}),
                    "generic_execution_status": "not_verified_by_this_matrix",
                } for row in matches],
            }
        # No assumed equivalence between a prestige record and a reset
        # preserve matrix. Signal possible mining leads, never certify them.
        candidate_rows = []
        for row in rows:
            data = row.get("data", {})
            if not isinstance(data, dict):
                continue
            hint_keys = [key for key in data
                         if any(term in key.lower()
                                for term in ("reset", "keep", "retain", "preserv", "offline", "auto"))]
            if hint_keys:
                candidate_rows.append({
                    "source_id": row["id"], "source_data_keys": sorted(hint_keys),
                    "evidence": row["evidence"], "status": "requires_manual_semantic_review",
                })
        results.append({
            "game_id": game,
            "source_record_count": len(rows),
            "mechanisms": mechanisms,
            "reset_preservation_or_offline_review_candidates": candidate_rows,
            "complete_reset_preservation_matrix_verified": False,
            "cross_layer_effect_order_verified": False,
            "generic_full_game_execution_verified": False,
        })
    return {
        "status": "inventory_mechanism_audit_only",
        "game_count": len(results),
        "inventory_source_record_count": inventory["source_record_count"],
        "mechanism_kind_contract": {key: sorted(kinds) for key, kinds in MECHANISMS.items()},
        "games": results,
        "priorities": [
            "Extract source function plus boundary for automation unlock/purchase/activation/trigger.",
            "Record explicit layer gates and source-defined layer graph; do not infer from prestige names.",
            "Build reset reward, cascading reset and conditional preservation matrix from pinned source.",
            "Record milestone conditions, effects, ordering and offline/time dependencies.",
            "Validate representative original states before generic runtime mapping.",
        ],
        "caveat": (
            "A missing record means NOT RECORDED in this inventory, not an absent "
            "game mechanic. A present record is source evidence, not verified "
            "simulator execution, complete reset semantics, or M3 certification."
        ),
    }


def main(argv=None):
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    result = json.dumps(build_system_matrix(root=args.root), ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.write_text(result, encoding="utf-8")
    else:
        print(result, end="")


if __name__ == "__main__":
    main()
