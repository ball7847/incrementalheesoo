"""Source-scoped Calculator Evolution 1.1.37 -> generic economy bridge.

Use REAL mined original records and five source-VM/native UI policy
measurements. Replay only constant-program, unchanged-purchase intervals
in the generic Decimal simulator. Source SHOP, programme choices, CPU bulk,
research and reset mechanics are deliberately *not* modeled or invented.
"""
from collections import Counter
from decimal import Decimal
from hashlib import sha256
import json
from pathlib import Path

from .experiments import configured_run
from .model import amount, build_model

ROOT = Path(__file__).resolve().parents[1]
RECORDS = ROOT / "games/ce/records.json"
OBSERVATIONS = ROOT / "games/ce/cpu-base-purchase-order-samples.json"
MINED_SOURCE_PIN = "5915cc2917923b8c7c5e646c5304a7ae9db3379f"
POLICIES = ("cpu-first", "base-first", "cpu-only", "base-only", "no-buy")
SUPPORTED_SEGMENT = "constant Money-production interval with no new purchases or programme switch"


def _file(path):
    raw = Path(path).read_bytes()
    return json.loads(raw), sha256(raw).hexdigest()


def _validate(records, evidence, *, audit_ce_original=True):
    if (not isinstance(records, list) or len(records) != 187
            or any(row.get("game_id") != "ce" or row.get("version_id") != "1.1.37-web"
                   or row.get("status") != "VERIFIED" for row in records)):
        raise ValueError("Calculator Evolution pinned 187-record inventory mismatch")
    ids = [record["id"] for record in records]
    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate CE source economic ID")
    required = {"ce/shop/cpu", "ce/shop/0/1",
                "ce/formula/calcShopCost", "ce/program/1"}
    if not required <= set(ids):
        raise ValueError("Missing source CPU/Base/ShopCost/Mine records")
    by_id = {row["id"]: row for row in records}
    for key in required:
        if not by_id[key].get("evidence"):
            raise ValueError(f"No original source location for {key}")
    if (evidence.get("game_id") != "ce"
            or evidence.get("version_id") != "1.1.37-web"
            or evidence.get("start_state_provenance") != "game_initialization"
            or evidence.get("model_level") != "M2"
            or evidence.get("scheduler", {}).get("step_ms") != 33
            or evidence.get("scheduler", {}).get("horizon_ms") != 240000
            or evidence.get("normal_play_verified") is not False):
        raise ValueError("CE 33ms original policy contract mismatched")
    scenarios = evidence.get("scenarios")
    if (not isinstance(scenarios, list) or len(scenarios) != 5
            or set(row["policy"] for row in scenarios) != set(POLICIES)):
        raise ValueError("Five distinct original CE UI/VM policies required")
    if audit_ce_original:
        # This checks source-pinned five native UI summaries against separate
        # original source VM policy traces, not unprovided live browser bytes.
        from importlib.util import module_from_spec, spec_from_file_location
        reference = ROOT / "growth-models/ce_original_shop_policy_analysis.py"
        spec = spec_from_file_location("_source_ce_shop_analysis", reference)
        module = module_from_spec(spec)
        spec.loader.exec_module(module)
        validated = module.analyze()
        if (validated["source_commit"] != MINED_SOURCE_PIN
                or validated["policy_count"] != 5
                or validated["source_original_shop_purchase_timings_equal_partial_VM_count"] != 5):
            raise ValueError("Actual CE original 5-policy source contract failed")
    return by_id


def _segment_model(first, last):
    """One observed CE constant-rate interval as an ordinary generic model."""
    t0, t1 = first["elapsed_ms"], last["elapsed_ms"]
    dt = t1 - t0
    if dt <= 0 or dt % 33:
        raise ValueError("CE checkpoint must lie on exact 33ms clock")
    return {
        "name": "CE original Money interval only, NOT a complete original game",
        "precision": 48,
        "currencies": {
            "money": {
                "initial": str(amount(first["money"])),
                "rate": str(amount(first["money_per_second"])),
            }
        },
        "actions": {},
        "simulation": {
            "duration": str(Decimal(dt) / 1000),
            "step": "0.033", "policy": {"mode": "idle", "priority": []},
        },
    }


def ce_original_economy_bridge(*, records_path=RECORDS,
                               observations_path=OBSERVATIONS):
    records, records_sha = _file(records_path)
    evidence, observations_sha = _file(observations_path)
    source_records = _validate(records, evidence)
    kinds = Counter(row["kind"] for row in records)
    # First-tier CPU cost is C(n=0)=(3+0/9)^0 / 50 = 0.02
    # from ce/formula/calcShopCost. Base tier 1 is the source-record
    # literal, not an invented price from the generic simulator.
    cpu_first_cost = Decimal("1") / Decimal("50")
    base_first_cost = amount(source_records["ce/shop/0/1"]["data"]["base_cost_money"])
    if source_records["ce/formula/calcShopCost"]["data"]["original_symbol"] != "calcShopCost":
        raise ValueError("Original Calculator Evolution shop formula identity changed")
    canonical_cost = {"cpu": cpu_first_cost, "base": base_first_cost}
    first_purchase = {}
    result_policies = []
    segments = []
    for name in POLICIES:
        policy = next(item for item in evidence["scenarios"]
                      if item["policy"] == name)
        events = policy["events"]
        checkpoints = policy["checkpoints"]
        for kind, ident in (("cpu", "ce/shop/cpu"), ("base", "ce/shop/0/1")):
            times = [entry["at_ms"] for entry in events
                     if entry.get("item") == kind and entry.get("name") == "shopBuy"]
            if len(times) > 1:
                raise ValueError("Unexpected repeated early source shop purchase")
            first_purchase[(name, kind)] = times[0] if times else None
        # Actual original shopBuy event Money debits must agree with
        # the source-verified first CPU and Base price independently.
        for event in events:
            if event.get("name") != "shopBuy" or event.get("item") not in canonical_cost:
                raise ValueError("Unrecognized original early-shop event")
            item = event["item"]
            paid = amount(event["money_before"]) - amount(event["money_after"])
            if (event["from_level"] != 0 or event["to_level"] != 1
                    or paid != canonical_cost[item]):
                raise ValueError(f"Original {item} purchase debit diverges from mined cost")
        bought = policy["buys"]
        if (int(bought["cpu"]) != int(first_purchase[(name, "cpu")] is not None)
                or int(bought["base"]) != int(first_purchase[(name, "base")] is not None)):
            raise ValueError("CE source shop purchase flags do not match events")
        if (int(policy["final"]["cpu_level"]) != bought["cpu"]
                or int(policy["final"]["base_level"]) != bought["base"]):
            raise ValueError("CE final shop levels conflict with original events")
        if not checkpoints:
            raise ValueError("Missing original 33ms CE checkpoints")
        original_count = 0
        validated_count = 0
        for before, after in zip(checkpoints, checkpoints[1:]):
            t0, t1 = before["elapsed_ms"], after["elapsed_ms"]
            stable = (t0 >= 145002
                      and before["active_program"] == after["active_program"] == 1
                      and before["cpu_level"] == after["cpu_level"]
                      and before["base_level"] == after["base_level"]
                      and before["money_per_second"] == after["money_per_second"]
                      and not any(t0 < evt["at_ms"] <= t1 for evt in events))
            if not stable:
                continue
            original_count += 1
            model = _segment_model(before, after)
            build_model(model)
            sim = configured_run(model, record_samples=False)
            observed_money = amount(after["money"])
            simulated_money = sim["samples"][-1]["balances"]["money"]
            observed_rate = amount(after["money_per_second"])
            simulated_rate = sim["samples"][-1]["rates"]["money"]
            equal = (simulated_money == observed_money
                     and simulated_rate == observed_rate)
            validated_count += int(equal)
            segments.append({
                "policy": name,
                "start_game_ms": t0,
                "end_game_ms": t1,
                "observed_money_start": amount(before["money"]),
                "observed_money_end": observed_money,
                "simulated_money_end": simulated_money,
                "money_delta": simulated_money - observed_money,
                "original_money_rate": observed_rate,
                "simulated_money_rate": simulated_rate,
                "exact_decimal_match": equal,
                "source_anchored": True,
            })
        result_policies.append({
            "policy": name,
            "first_cpu_purchase_ms": first_purchase[(name, "cpu")],
            "first_base_purchase_ms": first_purchase[(name, "base")],
            "final_money": amount(policy["final"]["money"]),
            "final_money_rate_per_second": amount(policy["final"]["money_per_second"]),
            "source_cost_debits_verified": len(events),
            "observed_stable_intervals": original_count,
            "exact_matched_intervals": validated_count,
            "all_eligible_intervals_matched": validated_count == original_count and original_count > 0,
        })
    coverage = []
    for row in records:
        kind = row["kind"]
        # A source catalog record is never silently considered an executable
        # model element; our only executable portion is a measured stable
        # currency-production interval.
        coverage.append({
            "source_id": row["id"],
            "kind": kind,
            "version_id": row["version_id"],
            "source_evidence": row["evidence"],
            "generic_model_status": "not_converted_to_executable_original_rule",
            "model_blocker": (
                "The source effect, purchasing/reset/UI rule, or formula semantics are not "
                "represented by the limited CE stable-interval bridge."
            ),
        })
    return {
        "status": ("scoped_original_money_intervals_exact"
                   if all(row["all_eligible_intervals_matched"] for row in result_policies)
                   else "scoped_original_money_interval_mismatch"),
        "game_id": "ce",
        "source_version": "1.1.37-web",
        "source_commit": MINED_SOURCE_PIN,
        "source_record_count": len(records),
        "first_tier_source_shop_cost_money": canonical_cost,
        "verified_source_shop_purchase_debit_count": sum(
            x["source_cost_debits_verified"] for x in result_policies),
        "first_cpu_effect_rate_ratio_from_original_policies": (
            next(row["final_money_rate_per_second"] for row in result_policies
                 if row["policy"] == "cpu-only")
            / next(row["final_money_rate_per_second"] for row in result_policies
                   if row["policy"] == "no-buy")),
        "source_record_counts_by_kind": dict(sorted(kinds.items())),
        "source_inventory_sha256": records_sha,
        "source_policy_observations_sha256": observations_sha,
        "source_inventory_element_coverage": coverage,
        "original_policy_count": len(result_policies),
        "original_policies": result_policies,
        "replayed_stable_interval_count": len(segments),
        "exact_replayed_stable_interval_count": sum(int(x["exact_decimal_match"]) for x in segments),
        "source_scoped_money_replays": segments,
        "supported_generic_model_scope": SUPPORTED_SEGMENT,
        "source_original_browser_json_bytes_independently_verified": False,
        "full_original_game_covered": False,
        "original_cpu_base_purchase_mechanics_reproduced_by_generic_engine": False,
        "automatic_balance_ready": False,
        "new_upgrade_original_runtime_verified": False,
    }
