"""Convert already-frozen TPT original browser observations to balance comparator rows.

This is a trace-format adapter, NOT a new Chromium execution or model parity.
"""
import argparse
from decimal import Decimal
from hashlib import sha256
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = "games/tpt/tpt-native-ui-two-prestige-summary.json"
EVIDENCE = "growth-models/tpt-scoped-two-prestige-m3-evidence.json"
PIN = "cec9198c8ce9a5c6d107179871cbe84fab92ae0d"
POLICIES = ("buy-now", "buy-at2", "no-p11")


def _time(value):
    return str(Decimal(value))


def reference_for(policy, *, root=ROOT):
    if policy not in POLICIES:
        raise ValueError(f"Unknown fixed TPT policy: {policy}")
    root = Path(root)
    source_file = root / SOURCE
    frozen_bytes = source_file.read_bytes()
    source = json.loads(frozen_bytes, parse_float=Decimal)
    evidence = json.loads((root / EVIDENCE).read_text(encoding="utf-8"), parse_float=Decimal)
    if (source.get("source_commit") != PIN or evidence.get("source_commit") != PIN
            or source.get("game_id") != "tpt" or evidence.get("game_id") != "tpt"
            or source.get("version_id") != "1.3.1"
            or source.get("original_html_vue_interface") is not True
            or source.get("source_native_50ms") is not True
            or source.get("normal_human_play_verified") is not False
            or evidence.get("evidence_level") != "E4"
            or evidence.get("model_level") != "M3"):
        raise ValueError("Original TPT frozen evidence scope or code pin does not match")
    original_policies = {row["policy"]: row for row in source["policies"]}
    verified_policies = {row["policy"]: row for row in evidence["policies"]}
    if set(original_policies) != set(POLICIES) or set(verified_policies) != set(POLICIES):
        raise ValueError("Frozen TPT policy registry is incomplete")

    row = original_policies[policy]
    verified = verified_policies[policy]
    first = Decimal(str(verified["first_prestige_ui_seconds"]))
    if first != 0:
        raise ValueError("Expected fresh TPT original first UI reset at zero")
    for source_key, verified_key in (("boughtAt", "p11_purchase_ui_seconds"),
                                      ("secondClickedAt", "second_prestige_ui_seconds")):
        native, grounded = row[source_key], verified[verified_key]
        if (native is None) != (grounded is None):
            raise ValueError(f"Frozen TPT policy event disagreement: {source_key}")
        if native is not None and Decimal(str(native)) != Decimal(str(grounded)):
            raise ValueError(f"Frozen TPT original UI time conflict: {source_key}")
    if row["readyAt"] != row["secondClickedAt"]:
        raise ValueError("TPT target must be the frozen actual UI click, not only readyAt")

    horizon = Decimal("25")
    observations = [{
        "label": "prestige:p#1", "status": "observed",
        "seconds": _time(first), "tolerance_seconds": "0",
    }]
    if row["boughtAt"] is None:
        observations.append({"label": "purchase:p11#1", "status": "right_censored",
                             "observed_until_seconds": _time(horizon)})
    else:
        observations.append({"label": "purchase:p11#1", "status": "observed",
                             "seconds": _time(row["boughtAt"]), "tolerance_seconds": "0"})
    if row["secondClickedAt"] is None:
        for label in ("prestige:p#2", "cycle:p#1"):
            observations.append({"label": label, "status": "right_censored",
                                 "observed_until_seconds": _time(horizon)})
    else:
        second = Decimal(str(row["secondClickedAt"]))
        for label, value in (("prestige:p#2", second), ("cycle:p#1", second - first)):
            observations.append({"label": label, "status": "observed",
                                 "seconds": _time(value), "tolerance_seconds": "0"})

    return {
        "scenario": {
            "initial_state_id": "tpt-1.3.1-fresh-points10-before-first-p",
            "policy_id": f"tpt-original-ui-{policy}",
            "time_unit": "game_seconds",
        },
        "source": {
            "kind": "external_original_runtime",
            "identifier": "tpt-pinned-original-vue-ui-frozen-observation",
            "path": SOURCE,
            "declared_sha256": sha256(frozen_bytes).hexdigest(),
            "pinned_source_commit": PIN,
            "source_evidence": EVIDENCE,
        },
        "observations": observations,
        "adapter_metadata": {
            "derived_from_already_frozen_original_observations": True,
            "original_browser_reexecuted_by_adapter": False,
            "comparison_model_calibrated_or_verified": False,
            "source_horizon_seconds": _time(horizon),
            "original_deployed_index_html_byte_equal": False,
            "normal_human_play_verified": False,
            "automatic_balance_ready": False,
        },
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--policy", choices=POLICIES, required=True)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    result = reference_for(args.policy)
    content = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.write_text(content, encoding="utf-8")
    else:
        print(content, end="")


if __name__ == "__main__":
    main()
