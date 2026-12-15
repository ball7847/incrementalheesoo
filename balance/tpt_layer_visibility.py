"""Source-backed TPT layerShown visibility matrix, distinct from actual unlock.

The 17 injected states are an unordered test portfolio, not a progression path.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PINNED = "4dcf86048b79881113ff3ccef01d14c2a34876d10a19eb57a669b5ebd8445f04"


def audit_tpt_layer_visibility(*, root=ROOT):
    base = Path(root) / "games" / "tpt"
    vectors = json.loads((base / "all-layer-shown-samples.json").read_text(encoding="utf-8"))
    topology = json.loads((base / "layer-topology.json").read_text(encoding="utf-8"))
    if (vectors.get("game_id") != "tpt" or vectors.get("version_id") != "1.3.1"
            or topology.get("game_id") != "tpt" or topology.get("version_id") != "1.3.1"):
        raise ValueError("TPT version mismatch")
    if vectors.get("source_sha256") != PINNED:
        raise ValueError("Source layerShown SHA mismatch")
    selectors = vectors["selectors"]
    cases = vectors["cases"]
    if len(selectors) != 31 or len(cases) != 17 or vectors.get("observations") != 527:
        raise ValueError("TPT original visibility coverage changed")
    selector_ids = [row["layer"] for row in selectors]
    if len(selector_ids) != len(set(selector_ids)):
        raise ValueError("Duplicate layerShown source selectors")
    known = set(selector_ids)
    topology_nodes = {row["id"]: row for row in topology["nodes"]}
    if set(topology_nodes) - known:
        raise ValueError("Topology references missing visibility selector")
    seen_cases = set()
    counts = dict.fromkeys(selector_ids, 0)
    case_summaries = []
    for case in cases:
        name = case["name"]
        visible = case["visible"]
        if name in seen_cases or not isinstance(visible, list) or len(visible) != len(set(visible)):
            raise ValueError("Duplicate case or duplicate visible layer")
        if set(visible) - known:
            raise ValueError("Original visibility vector contains unknown layer")
        seen_cases.add(name)
        for ident in visible:
            counts[ident] += 1
        case_summaries.append({
            "injected_state": name,
            "visible_layer_ids": visible,
            "visible_count": len(visible),
            "source_gameplay_reachable": None,
            "save_state": {
                "unlocked_layers": case.get("unlocked", []),
                "milestones": case.get("milestones", []),
                "upgrades": case.get("upgrades", []),
                "achievements": case.get("achievements", []),
                "selection_active": case.get("selectionActive"),
                "selection_ui_shown": case.get("scShown"),
            },
        })
    items = []
    for row in selectors:
        ident = row["layer"]
        node = topology_nodes.get(ident)
        items.append({
            "layer_id": ident,
            "original_layerShown_line": row["line"],
            "visible_in_injected_cases": counts[ident],
            "not_visible_in_injected_cases": len(cases) - counts[ident],
            "source_topology_present": node is not None,
            "topology_row": node["row"] if node is not None else None,
            "topology_category": node["category"] if node is not None else None,
            "original_source": {
                "path": "js/layers.js", "sha256": PINNED,
                "line": row["line"],
            },
            "gameplay_unlock_or_prestige_eligibility_verified": False,
            "expected_unlock_seconds": None,
        })
    return {
        "status": "original_tpt_layerShown_injected_state_matrix",
        "game_id": "tpt", "version_id": "1.3.1",
        "source_sha256": PINNED,
        "selector_count": len(selectors),
        "injected_state_count": len(cases),
        "original_boolean_observation_count": len(selectors) * len(cases),
        "static_topology_node_count": len(topology_nodes),
        "static_topology_edge_count": len(topology["edges"]),
        "cases": case_summaries,
        "layers": items,
        "verified_layer_unlock_timings": 0,
        "whole_game_source_parity_certified": False,
        "automatic_balance_ready": False,
        "caveat": (
            "These are direct original layerShown predicate outputs over 17 "
            "artificially injected save vectors, NOT proven legal play states, "
            "unlock moments, reset eligibility, or observed progression order. "
            "Topology edges may be UI layout, not prerequisites."
        ),
    }


def main(argv=None):
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    result = json.dumps(audit_tpt_layer_visibility(root=args.root),
                        ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.write_text(result, encoding="utf-8")
    else:
        print(result, end="")


if __name__ == "__main__":
    main()
