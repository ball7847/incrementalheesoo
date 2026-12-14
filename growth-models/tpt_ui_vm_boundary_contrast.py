"""Derive TPT source-pinned UI versus isolated Decimal and partial VM clock gaps.

No new original browser or VM execution is performed.
"""
from decimal import Decimal
from pathlib import Path
import argparse
import json

ROOT = Path(__file__).resolve().parents[1]
PATHS = {
    "ui": "games/tpt/tpt-native-ui-two-prestige-summary.json",
    "clock": "games/tpt/first-p11-clock-sensitivity-samples.json",
    "decimal": "games/tpt/p11-decimal-grid-boundary-samples.json",
}
POLICIES = {"buy-now": "first0_buy0", "buy-at2": "first0_buy2"}


def calculate(root=ROOT):
    data = {key: json.loads((Path(root) / path).read_text(encoding="utf-8"),
                             parse_float=Decimal) for key, path in PATHS.items()}
    ui, clock, decimal = (data[key] for key in ("ui", "clock", "decimal"))
    if any(item.get("game_id") != "tpt" or item.get("version_id") != "1.3.1"
           for item in (ui, clock, decimal)):
        raise ValueError("Pinned original TPT version mismatch")
    if not (ui.get("source_native_50ms") is True and clock.get("normal_browser_crosscheck") is False
            and decimal.get("model_level") == "M1" and decimal.get("evidence_level") == "E2"):
        raise ValueError("Original observation/model evidence scopes changed")
    decimal_005 = next(item for item in decimal["clocks"] if item["dt"] == Decimal("0.05"))
    if (decimal_005["firstReachedTick"] != 200 or
            Decimal(str(decimal_005["firstReachedSeconds"])) != 10):
        raise ValueError("Isolated 50ms Decimal threshold baseline changed")
    vm = {item["policy"]: next(x for x in item["clocks"] if x["dt_seconds"] == Decimal("0.05"))
          for item in clock["policies"]}
    original = {item["policy"]: item for item in ui["policies"]}
    rows = []
    for label, partial in POLICIES.items():
        a, b = original[label], vm[partial]
        ui_event = Decimal(str(a["secondClickedAt"]))
        partial_event = Decimal(str(b["second_prestige_seconds"]))
        buy_time = Decimal(str(a["boughtAt"]))
        if buy_time != Decimal(str(b["p11_buy_seconds"])):
            raise ValueError(f"Policy buy time is not aligned for {label}")
        rows.append({
            "policy": label,
            "purchase_seconds": buy_time,
            "original_vue_UI_second_reset_seconds": ui_event,
            "previous_partial_source_VM_second_reset_seconds": partial_event,
            "UI_minus_partial_VM_seconds": ui_event - partial_event,
            "isolated_decimal_at_50ms_seconds": Decimal(str(decimal_005["firstReachedSeconds"])),
            "source_runtime_reexecuted": False,
        })
    no_buy = original["no-p11"]
    if no_buy["secondClickedAt"] is not None or no_buy["boughtAt"] is not None:
        raise ValueError("Original no-p11 source is not right censored")
    return {
        "game_id": "tpt",
        "source_commit": ui["source_commit"],
        "input_files": PATHS,
        "source_evidence_scope": "previously frozen native Vue UI M3-scoped and partial VM M2 and isolated Decimal M1",
        "new_original_execution": False,
        "clock_dt_seconds": Decimal("0.05"),
        "isolated_decimal_50ms_first_threshold_seconds": Decimal(str(decimal_005["firstReachedSeconds"])),
        "isolated_decimal_50ms_boundary_balance": decimal_005["atMathematicalBoundary"],
        "ui_vs_partial_vm": rows,
        "no_p11": {"second_reset": None, "observed_until_seconds": Decimal(25)},
        "root_cause_proven": False,
        "decimal_50ms_drift_alone_explains_ui_gap": False,
        "new_M3_certification": False,
        "automatic_balance_ready": False,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    data = calculate()
    if args.check:
        if [r["UI_minus_partial_VM_seconds"] for r in data["ui_vs_partial_vm"]] != [
                Decimal("0.05"), Decimal("0.05")]:
            raise AssertionError("Frozen UI-vs-partial-source-VM boundary drift changed")
    print(json.dumps(data, default=str, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
