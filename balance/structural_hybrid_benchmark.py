"""Measured synthetic hybrid-vs-fixed structural runtime benchmark.

Checks true fixed-tick parity in a bounded run that includes an automation,
paid layer, milestone multiplier and scheduled reset. Long runs use only
the verified hybrid lane, without claiming a measured long-run speedup ratio.
"""
import argparse
from decimal import Decimal
import json
from pathlib import Path
from time import perf_counter

from .model import build_model
from .structural_lifecycle import build_structure
from .automation_lifecycle_runtime import run_automation_lifecycle


def structural_hybrid_benchmark(*, baseline_ticks=10000, game_days=28):
    if (isinstance(baseline_ticks, bool) or not isinstance(baseline_ticks, int)
            or not 1200 <= baseline_ticks <= 30000):
        raise ValueError("Baseline requires 1200..30000 fixed game ticks")
    if (isinstance(game_days, bool) or not isinstance(game_days, int)
            or not 1 <= game_days <= 28):
        raise ValueError("One to 28 synthetic game-days required")
    economy = build_model({
        "currencies": {
            "ore": {"initial": "0", "rate": "2"},
            "core": {"initial": "0", "rate": "0"}},
        "actions": {
            "miner": {"cost": {"ore": "500"}, "ratio": "2",
                      "max_level": 2, "production": {"ore": "1"}}},
    })
    structure = build_structure({
        "milestones": {"ready": {
            "requires": [{"type": "currency_at_least", "id": "ore", "value": "1000"}],
            "effect": {"type": "production_multiplier", "currency": "ore",
                       "factor": "2"}}},
        "layers": {"upper": {
            "requires": [{"type": "milestone_achieved", "id": "ready"}],
            "cost": {"ore": "800"}}},
        "automations": {"auto": {
            "requires": [{"type": "layer_unlocked", "id": "upper"}],
            "cost": {"ore": "300"}, "operation": "purchase_action",
            "target": "miner", "interval": "600"}},
        "resets": {"rebirth": {
            "requires": [{"type": "layer_unlocked", "id": "upper"}],
            "reset_currencies": ["ore"],
            "reset_actions": ["miner"],
            "reset_milestones": ["ready"], "reset_layers": ["upper"],
            "reset_automations": ["auto"],
            "reward_currency": "core", "reward_amount": "1"}},
    }, currencies=list(economy.currencies), actions=list(economy.actions))
    def schedule(horizon):
        return [{"time": str(time), "id": "rebirth"}
                for time in (5000, 7*86400, 14*86400) if time <= horizon]

    short = str(baseline_ticks)
    short_schedule = schedule(baseline_ticks)
    start = perf_counter()
    baseline = run_automation_lifecycle(
        economy, structure, short, "1", reset_schedule=short_schedule,
        accelerated=False, max_ticks=30000)
    mid = perf_counter()
    fast = run_automation_lifecycle(
        economy, structure, short, "1", reset_schedule=short_schedule,
        accelerated=True, max_ticks=30000)
    end = perf_counter()
    for key in ("state", "events", "unlocked_automations",
                "trigger_attempts", "executed_actions",
                "reset_counts", "scheduled_reset_count"):
        if baseline[key] != fast[key]:
            raise ValueError(f"Hybrid diverged from exact baseline: {key}")
    if not baseline["executed_actions"]:
        raise ValueError("Benchmark fails to exercise actual automation purchase")
    if not baseline["scheduled_reset_count"] and baseline_ticks >= 5000:
        raise ValueError("Expected at least one baseline scheduled reset")
    seconds = game_days * 86400
    long_start = perf_counter()
    long_result = run_automation_lifecycle(
        economy, structure, str(seconds), "1",
        reset_schedule=schedule(seconds), accelerated=True,
        max_ticks=seconds, max_evaluations=100000)
    long_end = perf_counter()
    return {
        "status": "measured_synthetic_dynamic_structural_benchmark",
        "baseline_game_ticks": baseline_ticks,
        "baseline_fixed_wall_seconds": mid-start,
        "baseline_hybrid_wall_seconds": end-mid,
        "baseline_state_events_and_counters_identical": True,
        "baseline_hybrid_tick_evaluations": fast["tick_evaluations"],
        "baseline_fixed_tick_evaluations": baseline["tick_evaluations"],
        "baseline_fixed_ticks_avoided": fast["fixed_ticks_avoided"],
        "baseline_automatic_action_count": sum(baseline["executed_actions"].values()),
        "baseline_reset_count": baseline["scheduled_reset_count"],
        "long_horizon_game_days": game_days,
        "long_horizon_game_seconds": seconds,
        "long_horizon_theoretical_fixed_ticks": seconds,
        "long_horizon_hybrid_wall_seconds": long_end-long_start,
        "long_horizon_hybrid_tick_evaluations": long_result["tick_evaluations"],
        "long_horizon_fixed_ticks_avoided": long_result["fixed_ticks_avoided"],
        "long_horizon_scheduled_resets": long_result["scheduled_reset_count"],
        "long_horizon_automatic_action_count":
            sum(long_result["executed_actions"].values()),
        "long_horizon_final_balances":
            {key: str(value) for key, value in long_result["state"]["balances"].items()},
        "original_game_parity_verified": False,
        "full_horizon_fixed_tick_speedup_measured": False,
        "real_human_28_days_modeled": False,
        "automatic_balance_ready": False,
        "caveat": (
            "A synthetic economically dynamic scenario only. CPU times are "
            "single environment-dependent measurements. Long baseline is "
            "not run; no full-horizon speedup factor is inferred."
        ),
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline-ticks", type=int, default=10000)
    parser.add_argument("--game-days", type=int, default=28)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    result = json.dumps(structural_hybrid_benchmark(
        baseline_ticks=args.baseline_ticks, game_days=args.game_days),
        ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.write_text(result, encoding="utf-8")
    else:
        print(result, end="")


if __name__ == "__main__":
    main()
