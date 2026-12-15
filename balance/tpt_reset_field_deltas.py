"""Derive observed before/after field delta matrix from TPT's real VM probe.

This is a *recorded-state comparison*; an unchanged value does not establish a
universal retention rule, and a changed value need not be layerDataReset alone.
"""
from collections import Counter, defaultdict
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LAYER_SHA = "4dcf86048b79881113ff3ccef01d14c2a34876d10a19eb57a669b5ebd8445f04"


def audit_tpt_reset_field_deltas(*, root=ROOT):
    base = Path(root) / "games" / "tpt"
    evidence = json.loads((base / "early-integrated-rowreset-samples.json").read_text(encoding="utf-8"))
    topo = json.loads((base / "all-reset-effect-map.json").read_text(encoding="utf-8"))
    if evidence.get("game_id") != "tpt" or evidence.get("version_id") != "1.3.1":
        raise ValueError("TPT scenario version mismatch")
    if (evidence["source_sha256"]["layers"] != LAYER_SHA
            or topo.get("source_sha256") != LAYER_SHA):
        raise ValueError("Pinned original TPT layer SHA mismatch")
    declared = {rec["layer"]: rec for rec in topo["records"]}
    scenarios = evidence["scenarios"]
    if len(scenarios) != evidence["summary"]["scenarios"] or len(scenarios) != 24:
        raise ValueError("Integrated scenario count changed")
    expected_conditions = {v["id"] for v in evidence["condition_vectors"]}
    expected_resetters = set(evidence["resetters"])
    observed_scenario_pairs = set()
    per_field = defaultdict(Counter)
    scenario_deltas = []
    all_layers = set()
    total_pairs = 0
    changed_pairs = 0
    for scenario in scenarios:
        resetter, condition = scenario["resetter"], scenario["condition"]
        if resetter not in expected_resetters or condition not in expected_conditions:
            raise ValueError("Unexpected resetter/condition")
        scenario_key = (resetter, condition)
        if scenario_key in observed_scenario_pairs:
            raise ValueError("Duplicate injected state")
        observed_scenario_pairs.add(scenario_key)
        before, after = scenario["before"], scenario["after"]
        if set(before) != set(after) or set(before) - set(declared):
            raise ValueError("Unmatched or unknown layer state")
        all_layers.update(before)
        layers = {}
        for layer in sorted(before):
            if set(before[layer]) != set(after[layer]):
                raise ValueError("Before/after field keys differ")
            changed = []
            unchanged = []
            for field in sorted(before[layer]):
                total_pairs += 1
                if before[layer][field] == after[layer][field]:
                    unchanged.append(field)
                    per_field[(layer, field)]["unchanged"] += 1
                else:
                    changed.append(field)
                    per_field[(layer, field)]["changed"] += 1
                    changed_pairs += 1
            layers[layer] = {
                "changed_fields": changed,
                "unchanged_fields": unchanged,
                "source_doReset_line": declared[layer]["method_line"],
            }
        scenario_deltas.append({
            "resetter": resetter,
            "condition": condition,
            "observed_layer_changes": layers,
            "original_reset_callback_calls": scenario["source_reset_calls"],
        })
    if observed_scenario_pairs != {
        (resetter, condition)
        for resetter in expected_resetters for condition in expected_conditions
    }:
        raise ValueError("Integrated condition-vector grid is incomplete")
    fields = []
    for (layer, field), counts in sorted(per_field.items()):
        changed = counts["changed"]
        unchanged = counts["unchanged"]
        fields.append({
            "layer": layer,
            "field": field,
            "observed_changes": changed,
            "observed_equal_values": unchanged,
            "observed_cases": changed + unchanged,
            "observed_pattern": (
                "always_changed_in_sample" if not unchanged else
                "always_equal_in_sample" if not changed else
                "mixed_across_sample"
            ),
            "source_line": declared[layer]["method_line"],
            "retention_rule_verified_for_all_game_states": False,
        })
    return {
        "status": "tpt_original_vm_early_rowreset_observed_field_deltas",
        "game_id": "tpt", "version_id": "1.3.1",
        "source_sha256": evidence["source_sha256"],
        "integrated_scenario_count": len(scenario_deltas),
        "observed_layer_count": len(all_layers),
        "observed_layers": sorted(all_layers),
        "layer_state_pairs": len(all_layers) * len(scenario_deltas),
        "field_comparisons": total_pairs,
        "fields_with_changed_values": changed_pairs,
        "per_field_aggregate": fields,
        "per_scenario_changes": scenario_deltas,
        "scope": evidence["scope"],
        "source_runtime_reexecuted_now": False,
        "all_28_layer_retention_verified": False,
        "generic_engine_reset_parity_verified": False,
        "automatic_balance_ready": False,
        "caveat": (
            "Recorded source VM snapshots from 24 injected scenarios, not "
            "normal-play reachable states. Same-valued fields are NOT proof "
            "of retention, and differences can include rowReset or other "
            "callbacks besides the target doReset."
        ),
    }


def main(argv=None):
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    report = json.dumps(audit_tpt_reset_field_deltas(root=args.root),
                        ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.write_text(report, encoding="utf-8")
    else:
        print(report, end="")


if __name__ == "__main__":
    main()
