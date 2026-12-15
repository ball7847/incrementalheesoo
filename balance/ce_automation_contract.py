"""CE source-record automation contracts with explicit unsupported runtime semantics.

No full automation engine or original source re-execution is implied.
"""
import json
from pathlib import Path

from .six_native_coverage import ROOT, audit_six_native_game_mining

QUANTUM_IDS = tuple(f"ce/quantum/{number}" for number in range(51, 58))
PROGRAM_ID = "ce/program/5"


def ce_automation_contract(*, root=ROOT):
    base = Path(root)
    # Fail rather than silently using edited or broken mined provenance.
    audit_six_native_game_mining(root=base)
    records = json.loads((base / "games/ce/records.json").read_text(encoding="utf-8"))
    automation = {item["id"]: item for item in records if item["kind"] == "automation"}
    if set(automation) != set(QUANTUM_IDS) | {PROGRAM_ID}:
        raise ValueError("CE automation inventory changed: review semantics manually")
    upgrades = []
    for ident in QUANTUM_IDS:
        item = automation[ident]
        data = item["data"]
        if (data.get("upgrade_id") != ident.rsplit("/", 1)[1]
                or not isinstance(data.get("base_cost_qubit_capacity"), str)
                or not data.get("display_reward_text")
                or data.get("challenge_double_cost") != [3, 7]):
            raise ValueError(f"Unexpected quantum automation source contract: {ident}")
        upgrades.append({
            "source_id": ident,
            "upgrade_id": data["upgrade_id"],
            "display_name": item["name"]["original"],
            "display_reward_text": data["display_reward_text"],
            "base_capacity_requirement": data["base_cost_qubit_capacity"],
            "challenge_cost_modifier_recorded": {"challenges": [3, 7], "operator": "multiply_by_2"},
            "purchase_payment_mode": "qubit_capacity_usage_not_simple_balance_debit",
            "source_evidence": item["evidence"],
            "unlock_condition": None,
            "activation_schedule": None,
            "supported_by_generic_spend_currency_automation": False,
        })
    program = automation[PROGRAM_ID]
    data = program["data"]
    if data.get("activation") != "shopBought[3] ≥1":
        raise ValueError("Unexpected CE Auto_Upgrader activation condition")
    return {
        "game": "ce",
        "source_record_count": len(automation),
        "quantum_automation_unlocks": upgrades,
        "program_automation": {
            "source_id": PROGRAM_ID,
            "display_name": program["name"]["original"],
            "recorded_activation_condition": data["activation"],
            "recorded_tick_effect": data["effect"],
            "source_evidence": program["evidence"],
            "tick_frequency_seconds": None,
            "purchase_time_seconds": None,
            "generic_runtime_equivalence_verified": False,
        },
        "status": "pinned_source_record_contract_not_runtime_implementation",
        "unknowns": [
            "Quantum automation unlock prerequisite beyond recorded quantum upgrade availability",
            "Exact capacity accounting and activation toggle precedence in original runtime",
            "Auto_Upgrader interval, priority, loop interaction and save/offline behavior",
            "Exact first unlock/purchase/activation source-game times",
        ],
        "generic_mapping_blocked": True,
        "reason": (
            "Quantum upgrades consume capacity usage rather than directly subtracting "
            "a simple currency balance; no matching generic capacity model exists."
        ),
    }


def main(argv=None):
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    payload = json.dumps(ce_automation_contract(root=args.root), indent=2, ensure_ascii=False) + "\n"
    if args.output:
        args.output.write_text(payload, encoding="utf-8")
    else:
        print(payload, end="")


if __name__ == "__main__":
    main()
