"""Adapt pinned Shark second-Prestige original UI traces to design observations.

The Shark 7200s after-first-reset policy data are M2 and are not the separate
scoped E4/M3 first-s2 evidence. This adapter does NOT re-run the original.
"""
import argparse
from decimal import Decimal
from hashlib import sha256
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = "games/shark/second-prestige-7200s-summary.json"
PIN = "7c4003568bc62e070cb35e612674efce9ee2ef90"
POLICIES = ("buy-p1", "save-shard")


def _text(value):
    return str(Decimal(value))


def reference_for(policy, *, root=ROOT):
    if policy not in POLICIES:
        raise ValueError(f"Unknown Shark original policy: {policy}")
    frozen = (Path(root) / SOURCE).read_bytes()
    data = json.loads(frozen, parse_float=Decimal)
    if (data.get("game_id") != "shark" or data.get("version_id") != PIN
            or data.get("source_files_sha256_checked") != 56
            or data.get("model_level") != "M2"
            or data.get("normal_human_play_verified") is not False
            or data.get("automatic_balance_ready") is not False):
        raise ValueError("Pinned Shark original second Prestige scope mismatch")
    by_policy = {item["policy"]: item for item in data["policies"]}
    if set(by_policy) != set(POLICIES):
        raise ValueError("Shark original two-policy source set changed")
    row = by_policy[policy]
    first = Decimal(str(data["first_prestige_original_seconds"]))
    if (Decimal(str(row["firstReset"])) != first
            or Decimal(str(row["firstReady"])) > first
            or Decimal(str(row["secondReset"])) <= first
            or row["secondPrestigeMissingReason"] is not None
            or row["postResetHorizonSeconds"] != data["after_first_prestige_observation_limit_seconds"]
            or row["final"]["times"] != 2
            or row["reset"]["before"]["times"] != 1
            or row["reset"]["after"]["times"] != 2
            or Decimal(str(row["final"]["seconds"])) != Decimal(str(row["secondReset"]))):
        raise ValueError("Frozen Shark original UI Prestige event inconsistency")
    second = Decimal(str(row["secondReset"]))
    ready = Decimal(str(row["secondReadySinceFirstReset"]))
    if second - first - ready != Decimal("0.1"):
        raise ValueError("Second Shark original ready-vs-UI reset delay changed")
    if policy == "buy-p1":
        if row["p1BoughtAt"] is None or Decimal(str(row["p1BoughtAt"])) < first:
            raise ValueError("Shark immediate p1 source purchase is absent")
    elif row["p1BoughtAt"] is not None:
        raise ValueError("Shark saving policy unexpectedly purchases p1")

    observed = [
        {"label": "prestige:shark#1", "status": "observed",
         "seconds": _text(first), "tolerance_seconds": "0"},
        {"label": "prestige:shark#2", "status": "observed",
         "seconds": _text(second), "tolerance_seconds": "0"},
        {"label": "cycle:shark#1", "status": "observed",
         "seconds": _text(second - first), "tolerance_seconds": "0"},
    ]
    if row["p1BoughtAt"] is None:
        observed.append({"label": "purchase:p1#1", "status": "right_censored",
                         "observed_until_seconds": _text(second)})
    else:
        observed.append({"label": "purchase:p1#1", "status": "observed",
                         "seconds": _text(row["p1BoughtAt"]), "tolerance_seconds": "0"})
    return {
        "scenario": {
            "initial_state_id": "shark-official-7c400356-fresh-game",
            "policy_id": f"shark-source-10hz-{policy}",
            "time_unit": "game_seconds",
        },
        "source": {
            "kind": "external_original_runtime",
            "identifier": "shark-pinned-original-ui-two-prestige-M2",
            "path": SOURCE,
            "declared_sha256": sha256(frozen).hexdigest(),
            "pinned_source_commit": PIN,
        },
        "observations": observed,
        "adapter_metadata": {
            "derived_from_already_frozen_original_observations": True,
            "original_browser_reexecuted_by_adapter": False,
            "original_evidence_level": "M2",
            "comparison_model_calibrated_or_verified": False,
            "second_prestige_ready_since_first_reset_seconds": _text(ready),
            "second_prestige_UI_reset_since_first_reset_seconds": _text(second - first),
            "original_native_game_tick": "30fps game loop; scripted 10Hz foreground actions",
            "normal_human_play_verified": False,
            "automatic_balance_ready": False,
        },
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--policy", choices=POLICIES, required=True)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    payload = json.dumps(reference_for(args.policy), ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.write_text(payload, encoding="utf-8")
    else:
        print(payload, end="")


if __name__ == "__main__":
    main()
