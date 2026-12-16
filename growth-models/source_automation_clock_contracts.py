"""Audit existing pinned automation scheduler evidence without clock conversion."""
import argparse
import hashlib
import json
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "growth-models/source-automation-clock-contracts.json"


def _blob_sha(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


def validate_automation_contracts(manifest, root=ROOT):
    required = {"schema", "source_files", "full_game_automation_parity_verified",
                "source_deployment_parity_verified", "real_time_unlock_schedule_verified",
                "automatic_balance_ready"}
    if not isinstance(manifest, dict) or set(manifest) != required:
        raise ValueError("Invalid automation contract manifest")
    if manifest["schema"] != "source_pinned_automation_clock_contracts_v1":
        raise ValueError("Unexpected automation contract schema")
    if any(manifest[k] is not False for k in required - {"schema", "source_files"}):
        raise ValueError("Unsupported broad source-game certification")
    if set(manifest["source_files"]) != {"shark", "ce", "dd"}:
        raise ValueError("Only three pinned source-game fixture groups supported")
    payload = {}
    for game, entry in manifest["source_files"].items():
        if set(entry) != {"file", "blob_sha", "scope"}:
            raise ValueError("Unexpected source provenance fields")
        path = entry["file"]
        if (not isinstance(path, str) or not path.startswith(f"games/{game}/")
                or ".." in Path(path).parts or not path.endswith(".json")):
            raise ValueError("Invalid pinned source fixture path")
        raw = (root / path).read_bytes()
        if _blob_sha(raw) != entry["blob_sha"]:
            raise ValueError("Pinned automation source blob SHA differs: " + game)
        data = json.loads(raw, parse_float=Decimal)
        if data.get("game_id") != game or data.get("scope") != entry["scope"]:
            raise ValueError("Pinned automation source scope differs: " + game)
        payload[game] = data

    shark, ce, dd = (payload[k] for k in ("shark", "ce", "dd"))
    if (shark["fps"] != 30 or Decimal(str(shark["min_interval"])) <= 0
            or not isinstance(shark["rows"], list) or len(shark["rows"]) != 23):
        raise ValueError("Shark automation runtime clock evidence differs")
    if (ce["time_unit"] != "source_tick_index"
            or ce["nominal_loop_seconds"] is not None
            or ce["automatic_balance_ready"] is not False
            or not isinstance(ce["rules"], list) or len(ce["rules"]) != 7):
        raise ValueError("CE automation tick scheduler evidence differs")
    if (dd["source_status"] != "CONFLICT"
            or dd["source_deployment_parity_verified"] is not False
            or dd["source_game_parity_verified"] is not False
            or dd["schedule"]["nominal_interval_ms"] != 500
            or dd["schedule"]["elapsed_basis"] != "Date.now() wall delta"
            or not isinstance(dd["automations"], list)
            or len(dd["automations"]) != 3):
        raise ValueError("DD deployed source discrepancy must be retained")

    rows = []
    for row in shark["rows"]:
        if not isinstance(row.get("default_unlock"), bool):
            raise ValueError("Shark unlock default evidence missing")
        rows.append({
            "game": "shark", "id": row["id"],
            "trigger_clock": "source_automation_interval_seconds",
            "source_interval_seconds": str(row["base_interval"]),
            "period_ticks": None,
            "unlock_predicate": None,
            "initially_unlocked": row["default_unlock"],
            "action": "source-specific-automatic-purchase",
            "evidence_scope": "isolated_original_source_vm_initial_state",
            "deployed_runtime_parity_verified": False,
            "first_unlock_time": None, "first_execution_time": None,
        })
    for rule in ce["rules"]:
        rows.append({
            "game": "ce", "id": "quantum_upgrade_" + rule["upgrade"],
            "trigger_clock": "source_tick_index",
            "source_interval_seconds": None,
            "period_ticks": rule["period_ticks"],
            "phase_ticks": rule["phase"],
            "unlock_predicate": "source Quantum upgrade " + rule["upgrade"],
            "initially_unlocked": None,
            "action": rule["operation"],
            "evidence_scope": "frozen_flags_single_dispatch",
            "deployed_runtime_parity_verified": False,
            "first_unlock_time": None, "first_execution_time": None,
        })
    for row in dd["automations"]:
        rows.append({
            "game": "dd", "id": row["id"],
            "trigger_clock": "nominal_callback_500ms_plus_wall_delta",
            "source_interval_seconds": None,
            "period_ticks": None,
            "unlock_predicate": row["unlock_gate"],
            "initially_unlocked": None,
            "action": row["action"],
            "evidence_scope": "pinned_repository_script_deployment_conflict",
            "deployed_runtime_parity_verified": False,
            "first_unlock_time": None, "first_execution_time": None,
        })
    # Every projected source rule carries the exact SHA-verified fixture it
    # came from, without claiming verification of full-game unlock timing.
    for row in rows:
        fixture=manifest["source_files"][row["game"]]
        row["source_file"]=fixture["file"]
        row["source_blob_sha"]=fixture["blob_sha"]
    if len({(row["game"], row["id"]) for row in rows}) != len(rows):
        raise ValueError("Duplicate source automation identifier")
    return {
        "status": "pinned_source_automation_clock_comparison",
        "source_game_count": 3,
        "observed_declaration_count": len(rows),
        "missing_games_in_this_comparison": ["ad", "imr", "tpt"],
        "automation_rules": rows,
        "original_full_game_parity_verified": False,
        "source_deployment_parity_verified": False,
        "real_time_unlock_schedule_verified": False,
        "automatic_balance_ready": False,
        "source_clock_conversion_performed": False,
        "caveat": (
            "Source clocks are incompatible: Shark reports an initial-state "
            "automation interval, CE a dispatch tick/phase, DD a nominal 500ms "
            "callback with Date.now wall delta and a known script.js source "
            "CONFLICT. These are source declarations or isolated runtime "
            "observations, NOT first unlock/execution times, deployed game "
            "parity, complete coverage of six games, or automatic balance."
        ),
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--index", type=Path, default=MANIFEST)
    args = parser.parse_args(argv)
    data = json.loads(args.index.read_text(encoding="utf-8"))
    print(json.dumps(validate_automation_contracts(data), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
