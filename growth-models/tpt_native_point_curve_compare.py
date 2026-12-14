"""Compare many original TPT Vue UI points/rate samples to scoped design model.

Original trace must come from the pinned fresh official Chromium UI path.
Event coincidence alone is not evidence of continuous balance equivalence.
"""
from decimal import Decimal
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from balance.experiments import configured_run
from balance.model import load_config

PIN = "cec9198c8ce9a5c6d107179871cbe84fab92ae0d"
POLICIES = ("buy-now", "buy-at2", "no-p11")
DEFAULT_TRACE = Path("tpt-original-point-curve.json")
ABSOLUTE_TOLERANCE = Decimal("1e-10")


def analyze(trace_path=DEFAULT_TRACE, *, tolerance=ABSOLUTE_TOLERANCE):
    path = Path(trace_path)
    contents = path.read_bytes()
    source = json.loads(contents, parse_float=Decimal)
    if (source.get("game_id") != "tpt" or source.get("version_id") != "1.3.1"
            or source.get("source_commit") != PIN
            or source.get("original_source_Vue_UI_executed") is not True
            or source.get("original_source_reexecuted") is not True
            or source.get("automatic_balance_ready") is not False):
        raise ValueError("Not a PINNED original TPT Vue UI trace")
    if [p["policy"] for p in source["policies"]] != list(POLICIES):
        raise ValueError("Unmatched original browser policies")
    if tolerance < 0:
        raise ValueError("Tolerance must not be negative")

    results = []
    for original in source["policies"]:
        policy = original["policy"]
        conf = load_config(ROOT / f"balance/examples/tpt-p11-source-cache-{policy}.json")
        assert conf["simulation"]["step"] == "0.05"
        assert conf["simulation"]["prestige_gate_mode"] == "source_preproduction_cache"
        actual = configured_run(conf, record_samples=True)
        by_time = {sample["time"]: sample for sample in actual["samples"]}
        expected_second = {"buy-now": Decimal("10.05"),
                           "buy-at2": Decimal("12.05"),
                           "no-p11": None}[policy]
        if original["clicked"] != expected_second:
            raise ValueError("Original reset event violates pinned original policy")
        if len(original["samples"]) < 10:
            raise ValueError("Insufficient original trace checkpoints")
        comparison = []
        biggest_points_error = biggest_rate_error = Decimal(0)
        total_abs_error = Decimal(0)
        for original_sample in original["samples"]:
            t = Decimal(str(original_sample["seconds"]))
            if t not in by_time:
                raise ValueError(f"Original timestamp not aligned to model tick: {t}")
            sample = by_time[t]
            original_balance = Decimal(original_sample["points"])
            original_rate = Decimal(original_sample["rate"])
            model_balance = sample["balances"]["points"]
            model_rate = sample["rates"]["points"]
            balance_error = abs(model_balance - original_balance)
            rate_error = abs(model_rate - original_rate)
            biggest_points_error = max(biggest_points_error, balance_error)
            biggest_rate_error = max(biggest_rate_error, rate_error)
            total_abs_error += balance_error
            original_p = Decimal(original_sample["p_points"])
            model_p = sample["balances"]["p_points"]
            original_upgrade = bool(original_sample["p11"])
            model_upgrade = actual["levels"]["p11"] >= 1 if t == Decimal(conf["simulation"]["duration"]) else None
            # Obtain upgrade state from transaction history, not the final level.
            purchased_by_t = any(event["type"] == "purchase" and event["id"] == "p11"
                                 and event["time"] <= t for event in actual["events"])
            if original_p != model_p or original_upgrade != purchased_by_t:
                raise AssertionError(f"Original state mismatch at {policy} {t} seconds")
            comparison.append({
                "seconds": t, "original_points": original_balance, "model_points": model_balance,
                "abs_error_points": balance_error,
                "original_rate": original_rate, "model_rate": model_rate,
                "abs_error_rate": rate_error, "p_points": original_p,
                "original_p11": original_upgrade,
            })
        if biggest_points_error > tolerance or biggest_rate_error > tolerance:
            raise AssertionError(f"TPT source-vs-model curve diverged: {policy}, "
                                 f"points_error={biggest_points_error}, rate_error={biggest_rate_error}")
        second_events = [event["time"] for event in actual["events"]
                         if event["type"] == "prestige" and event["id"] == "p"]
        if (second_events[1] if len(second_events) > 1 else None) != expected_second:
            raise AssertionError(f"Model reset time changed for {policy}")
        results.append({
            "policy": policy,
            "original_second_prestige_UI_seconds": expected_second,
            "model_second_prestige_seconds": second_events[1] if len(second_events)>1 else None,
            "checkpoint_count": len(comparison),
            "max_absolute_points_error": biggest_points_error,
            "mean_absolute_points_error": total_abs_error / Decimal(len(comparison)),
            "max_absolute_rate_error": biggest_rate_error,
            "points_within_tolerance": True,
            "rate_within_tolerance": True,
            "checkpoints": comparison,
        })
    return {
        "source_trace_sha256": sha256(contents).hexdigest(),
        "source_commit": PIN,
        "source_game": "tpt",
        "source_real_browser_reexecuted": True,
        "relative_originality": "pinned full original Vue P/p11/P UI, bounded 50ms synthetic game clock",
        "absolute_tolerance": tolerance,
        "total_checkpoints": sum(row["checkpoint_count"] for row in results),
        "models": results,
        "full_game_verified": False,
        "new_independent_M3_certification": False,
        "automatic_balance_ready": False,
    }


if __name__ == "__main__":
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument("--trace", type=Path, default=DEFAULT_TRACE)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--check", action="store_true")
    args=parser.parse_args()
    output=analyze(args.trace)
    if args.check:
        assert output["total_checkpoints"] >= 40
        assert len(output["models"]) == 3
    content=json.dumps(output,default=str,ensure_ascii=False,indent=2)+"\n"
    if args.output:
        args.output.write_text(content,encoding="utf-8")
    print("TPT_POINT_CURVE_COMPARISON="+json.dumps({
        "checkpoints":output["total_checkpoints"],
        "model_errors":[{"policy":r["policy"],"checkpoints":r["checkpoint_count"],
                         "max_points_error":str(r["max_absolute_points_error"]),
                         "max_rate_error":str(r["max_absolute_rate_error"])}
                        for r in output["models"]],
        "original_browser_verified":True,"full_game_verified":False
    },ensure_ascii=False))
