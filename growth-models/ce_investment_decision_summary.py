"""Source-scoped CE shop decision metrics, without invented payback time.

Native five-policy terminal observations are checked against source partial VM;
individual original purchase cash flows are from the partial VM, NOT assumed
independent native event witnesses.
"""
from decimal import Decimal
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
IDS = ("cpu-first", "base-first", "cpu-only", "base-only", "no-buy")


def analyze(root=ROOT):
    root = Path(root)
    native = json.loads((root / "growth-models/ce-original-five-shop-policy-evidence-20261215.json").read_text())
    vm = json.loads((root / "games/ce/cpu-base-purchase-order-samples.json").read_text())
    if (native.get("source_commit") != "5915cc2917923b8c7c5e646c5304a7ae9db3379f"
            or native.get("original_browser_policies_verified") != 5
            or native.get("original_files_sha256_checked") != 13
            or native.get("automatic_balance_ready") is not False):
        raise ValueError("CE source pin or evidence contract changed")
    observed = {r["policy"]: r for r in native["policies"]}
    partial = {r["policy"]: r for r in vm["scenarios"]}
    if set(observed) != set(IDS) or set(partial) != set(IDS):
        raise ValueError("All five matching policies required")
    baseline = observed["no-buy"]
    baseline_money = Decimal(baseline["money"])
    baseline_rate = Decimal(baseline["money_per_second"])
    rows = []
    for policy in IDS:
        row = observed[policy]
        source = partial[policy]
        if (Decimal(row["money"]) != Decimal(source["final"]["money"])
                or Decimal(row["money_per_second"]) != Decimal(source["final"]["money_per_second"])):
            raise ValueError("Native terminal money/rate differs from pinned source VM")
        costs = []
        for event in source["events"]:
            if event["name"] != "shopBuy":
                continue
            before = Decimal(event["money_before"])
            after = Decimal(event["money_after"])
            if before < after:
                raise ValueError("Original VM purchase increased liquid Money")
            costs.append({"item": event["item"], "purchase_game_seconds": Decimal(event["at_ms"]) / 1000,
                          "source_vm_money_before": before,
                          "source_vm_money_after": after,
                          "source_vm_spent": before - after})
        rows.append({
            "policy": policy, "purchase_count": len(costs),
            "partial_source_vm_purchases": costs,
            "native_ui_final_money": Decimal(row["money"]),
            "native_ui_final_rate": Decimal(row["money_per_second"]),
            "final_money_delta_vs_no_buy": Decimal(row["money"]) - baseline_money,
            "final_rate_delta_vs_no_buy": Decimal(row["money_per_second"]) - baseline_rate,
            "policy_purchase_times_agree_between_native_and_partial_vm": (
                row["cpuBought_ms"] == source["first"]["cpuBought"] and
                row["baseBought_ms"] == source["first"]["baseBought"]),
        })
    if any(not row["policy_purchase_times_agree_between_native_and_partial_vm"] for row in rows):
        raise ValueError("Source shop timings disagree")
    return {
        "game_id": "ce", "policy_count": 5,
        "observation_horizon_game_seconds": Decimal("239.976"),
        "rows": rows,
        "native_ui_terminal_values_source_vm_crosschecked": True,
        "individual_purchase_cash_flow_proven_by_native_ui_bytes": False,
        "per_purchase_payback_time_known": False,
        "native_original_json_sha_verified_here": False,
        "original_runtime_verified_for_generic_balance_model": False,
        "automatic_balance_ready": False,
    }


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = analyze()
    if args.check:
        lookup = {row["policy"]: row for row in result["rows"]}
        assert lookup["cpu-first"]["final_money_delta_vs_no_buy"] == Decimal("0.1813234")
        assert lookup["base-only"]["final_money_delta_vs_no_buy"] == Decimal("-0.0300000")
        assert lookup["cpu-only"]["final_rate_delta_vs_no_buy"] == Decimal("0.0021")
    payload = json.dumps(result, default=str, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.write_text(payload, encoding="utf-8")
    print(payload)
