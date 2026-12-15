"""Frozen-flag projection of CE's source calcQuantumAuto dispatcher.

Do not execute the returned plan blindly: original downstream resets may
modify subsequent guards in the same invocation. No elapsed time inferred.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
IDS = tuple(str(i) for i in range(51, 58))


def quantum_dispatch_contract(*, root=ROOT):
    root = Path(root)
    contract = json.loads((root / "games/ce/quantum-automation-dispatch.json").read_text(encoding="utf-8"))
    registry = json.loads((root / "sources/deployment-evidence.json").read_text(encoding="utf-8"))
    source = contract["source"]
    entries = [x for x in registry if x["game_id"] == "ce" and x["repository_path"] == source["path"]]
    if (len(entries) != 1 or entries[0]["sha256"] != source["sha256"]
            or entries[0]["comparison_commit"] != contract["comparison_commit"]):
        raise ValueError("CE dispatch source identity mismatch")
    if (contract["game_id"] != "ce" or contract["version_id"] != "1.1.37-web"
            or contract["time_unit"] != "source_tick_index"
            or contract["nominal_loop_seconds"] is not None
            or contract["automatic_balance_ready"] is not False):
        raise ValueError("Unexpected CE dispatch scope")
    rules = contract["rules"]
    if [r["upgrade"] for r in rules] != list(IDS):
        raise ValueError("Unexpected CE automation sequence")
    for idx, rule in enumerate(rules):
        if (rule["toggle_index"] != idx or rule["index"] != 4 + 7 * idx
                or rule["period_ticks"] not in (1, 10)
                or not 0 <= rule["phase"] < rule["period_ticks"]
                or rule["operation"] not in {"shopBuy", "researchBuy", "reboot", "quantum", "singularity"}
                or not isinstance(rule["arguments"], list) or not rule["arguments"]):
            raise ValueError("Unexpected CE dispatch rule")
    return contract


def project_quantum_dispatch(tick_index, owned_upgrades, toggles, *, root=ROOT):
    """Evaluate gates as if ownership/toggles stayed unchanged throughout."""
    if type(tick_index) is not int or tick_index < 0:
        raise ValueError("A nonnegative source tick index is required")
    if (not isinstance(owned_upgrades, (list, tuple, set))
            or any(not isinstance(x, str) for x in owned_upgrades)):
        raise ValueError("Owned upgrade identifiers must be strings")
    if (not isinstance(toggles, (list, tuple)) or len(toggles) != 7
            or any(type(x) not in (bool, int) or x not in (0, 1) for x in toggles)):
        raise ValueError("Seven explicit Boolean/0/1 toggle states are required")
    owned = set(owned_upgrades)
    contract = quantum_dispatch_contract(root=root)
    calls = []
    for rule in contract["rules"]:
        if (rule["upgrade"] in owned and toggles[rule["toggle_index"]]
                and (tick_index + rule["phase"]) % rule["period_ticks"] == 0):
            calls.extend({"upgrade": rule["upgrade"], "operation": rule["operation"],
                          "argument": arg} for arg in rule["arguments"])
    return {
        "status": "frozen_flag_source_dispatch_projection",
        "tick_index": tick_index, "calls": calls,
        "downstream_state_mutations_simulated": False,
        "elapsed_game_seconds": None, "first_unlock_time": None,
        "original_full_game_parity_verified": False, "automatic_balance_ready": False,
        "caveat": "Later original guards may change after a preceding purchase or reset.",
    }
