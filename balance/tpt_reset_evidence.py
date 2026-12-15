"""Cross-index TPT's 28 source reset callbacks and scoped execution probes.

Audits existing SHA-pinned mining artifacts, NOT new runtime parity.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TPT_LAYER_SHA = "4dcf86048b79881113ff3ccef01d14c2a34876d10a19eb57a669b5ebd8445f04"


def build_tpt_reset_evidence(*, root=ROOT):
    base = Path(root) / "games" / "tpt"
    files = {
        "ast": "all-reset-effect-map.json",
        "first_five": "five-layer-reset-samples.json",
        "next_ten": "other-reset-callbacks-samples.json",
        "final_thirteen": "remaining-reset-callbacks-samples.json",
        "integrated_early": "early-integrated-rowreset-samples.json",
    }
    data = {key: json.loads((base / file).read_text(encoding="utf-8"))
            for key, file in files.items()}
    for key, report in data.items():
        actual = (report["source_sha256"]["layers"] if key == "integrated_early"
                  else report["source_sha256"])
        if report.get("game_id") != "tpt" or report.get("version_id") != "1.3.1":
            raise ValueError(f"TPT source version mismatch: {key}")
        if actual != TPT_LAYER_SHA:
            raise ValueError(f"TPT source SHA mismatch: {key}")
    mapping = data["ast"]
    if len(mapping["records"]) != 28 or mapping["summary"]["reset_handlers"] != 28:
        raise ValueError("Unexpected original AST callback count")
    declarations = {}
    for record in mapping["records"]:
        ident = record["layer"]
        if ident in declarations:
            raise ValueError("Repeated AST reset handler")
        declarations[ident] = record
    groups = {
        "first_five": {row["layer"]: row for row in data["first_five"]["summary"]},
        "next_ten": {row["target"]: row for row in data["next_ten"]["summaries"]},
        "final_thirteen": {row["target"]: row for row in data["final_thirteen"]["summary"]},
    }
    if [len(groups[key]) for key in groups] != [5, 10, 13]:
        raise ValueError("Unexpected source callback execution group count")
    executed = {}
    for group, records in groups.items():
        for layer, record in records.items():
            if layer in executed or layer not in declarations:
                raise ValueError(f"Invalid or duplicate runtime callback: {layer}")
            source_line = record.get("original_line", record.get("source_line"))
            if source_line != declarations[layer]["method_line"]:
                raise ValueError(f"Source line mismatch: {layer}")
            executed[layer] = {"group": group, "source_line": source_line}
    if set(executed) != set(declarations):
        raise ValueError("Not all original reset callbacks have scoped VM observations")
    integrated = data["integrated_early"]
    scenarios = integrated["scenarios"]
    if len(scenarios) != 24 or integrated["summary"]["scenarios"] != 24:
        raise ValueError("Unexpected original early integrated reset scenario count")
    covered = set()
    for scenario in scenarios:
        if set(scenario["before"]) != set(scenario["after"]):
            raise ValueError("Mismatched before/after integrated reset layers")
        covered.update(scenario["after"])
    if not covered <= set(declarations):
        raise ValueError("Unknown layer in integrated state snapshots")
    records = []
    for layer, original in declarations.items():
        keep_fields = sorted({
            call["arg"] for call in original["callsites"]
            if call["fn"] == "keep.push" and isinstance(call.get("arg"), str)
        })
        records.append({
            "layer": layer,
            "row": original["row"],
            "original_doReset_line": original["method_line"],
            "original_doReset_end_line": original["method_end_line"],
            "source_sha256": original["source_sha256"],
            "declared_keep_field_candidates": keep_fields,
            "has_direct_player_writes_in_AST": bool(original["mutates_player"]),
            "static_conditional_count": sum(original["guards"].values()),
            "callback_vm_execution_group": executed[layer]["group"],
            "callback_directly_executed_in_original_vm": True,
            "whole_rowreset_final_field_sampled": layer in covered,
            "full_game_reset_semantics_certified": False,
            "original_source_refs": [{
                "path": "js/layers.js",
                "line_start": original["method_line"],
                "line_end": original["method_end_line"],
                "sha256": original["source_sha256"],
            }],
        })
    return {
        "status": "tpt_pinned_reset_evidence_cross_index",
        "game_id": "tpt", "version_id": "1.3.1",
        "source_sha256": TPT_LAYER_SHA,
        "original_reset_callbacks_in_AST": len(declarations),
        "scoped_original_callbacks_executed": len(executed),
        "execution_groups": {
            "first_five": len(groups["first_five"]),
            "next_ten": len(groups["next_ten"]),
            "final_thirteen": len(groups["final_thirteen"]),
        },
        "early_integrated_scenarios": len(scenarios),
        "early_integrated_sampled_layers": sorted(covered),
        "all_28_layer_full_reset_state_certified": False,
        "generic_simulator_parity_certified": False,
        "automatically_balance_eligible": False,
        "original_reset_callback_records": records,
        "caveat": (
            "All 28 original doReset callbacks were executed in controlled VM "
            "scenarios. The 24 integrated rowReset observations cover only an "
            "early subset of layers and injected states. AST keep.push candidates "
            "are not guaranteed runtime retention or full-game progression."
        ),
    }


def main(argv=None):
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    payload = json.dumps(build_tpt_reset_evidence(root=args.root),
                         ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.write_text(payload, encoding="utf-8")
    else:
        print(payload, end="")


if __name__ == "__main__":
    main()
