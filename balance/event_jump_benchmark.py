"""Measured, reproducible synthetic long-horizon event-jump benchmark.

No extrapolated original game speedup, no automatic balance certification.
"""
from decimal import Decimal
import json
from pathlib import Path
from time import perf_counter

from .engine import Policy, run
from .fast_idle import run_fast_idle
from .model import build_model


def benchmark_fixed_vs_event_jump(*, baseline_ticks=10000,
                                  game_days=28, step="0.05"):
    if (isinstance(baseline_ticks, bool) or not isinstance(baseline_ticks, int)
            or not 1 <= baseline_ticks <= 100000):
        raise ValueError("baseline_ticks must be 1..100000")
    if (isinstance(game_days, bool) or not isinstance(game_days, int)
            or not 1 <= game_days <= 365):
        raise ValueError("game_days must be 1..365")
    dt = Decimal(step)
    if not dt.is_finite() or dt <= 0:
        raise ValueError("step must be positive")
    model = build_model({
        "currencies": {"ore": {"rate": "0.5", "cap": "1000"}},
        "milestones": {"m1": {"currency": "ore", "threshold": "100"},
                       "m2": {"currency": "ore", "threshold": "1000",
                              "requires": ["m1"]}},
    })
    policy = Policy(priority=(), mode="idle")
    baseline_horizon = dt * baseline_ticks

    t0 = perf_counter()
    regular = run(model, policy, baseline_horizon, dt, record_samples=False)
    t1 = perf_counter()
    accelerated = run_fast_idle(model, policy, baseline_horizon, dt)
    t2 = perf_counter()
    if (regular["events"] != accelerated["events"]
            or regular["milestones"] != accelerated["milestones"]
            or regular["samples"][-1]["balances"] != accelerated["balances"]):
        raise ValueError("Benchmarks disagree on the same bounded segment")

    long_seconds = Decimal(game_days) * Decimal("86400")
    if long_seconds % dt != 0:
        raise ValueError("Long horizon must be exactly tick-aligned")
    theoretical_ticks = int(long_seconds // dt)
    t3 = perf_counter()
    long_run = run_fast_idle(model, policy, long_seconds, dt)
    t4 = perf_counter()

    return {
        "status": "measured_synthetic_constant_rate_benchmark",
        "baseline_fixed_ticks": baseline_ticks,
        "baseline_game_seconds": str(baseline_horizon),
        "baseline_fixed_wall_seconds": t1 - t0,
        "baseline_event_jump_wall_seconds": t2 - t1,
        "baseline_event_trace_identical": True,
        "long_horizon_game_days": game_days,
        "long_horizon_game_seconds": str(long_seconds),
        "theoretical_fixed_ticks_for_long_horizon": str(theoretical_ticks),
        "long_horizon_event_jump_wall_seconds": t4 - t3,
        "long_horizon_event_jump_count": long_run["jump_count"],
        "long_horizon_final_balances": {
            key: str(value) for key, value in long_run["balances"].items()
        },
        "long_horizon_final_milestones": {
            key: str(value) for key, value in long_run["milestones"].items()
        },
        "original_source_game_emulated": False,
        "real_player_days_modeled": False,
        "full_tick_original_game_speedup_measured": False,
        "automatic_balance_ready": False,
        "caveat": (
            "CPU wall seconds are machine-dependent single measurements. "
            "The long-horizon fixed-tick path is not run and no speedup "
            "ratio is extrapolated; only a synthetic constant-rate model "
            "is evaluated for that horizon."
        ),
    }


def main(argv=None):
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline-ticks", type=int, default=10000)
    parser.add_argument("--game-days", type=int, default=28)
    parser.add_argument("--step", default="0.05")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    report = benchmark_fixed_vs_event_jump(
        baseline_ticks=args.baseline_ticks,
        game_days=args.game_days, step=args.step)
    payload = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.write_text(payload, encoding="utf-8")
    else:
        print(payload, end="")


if __name__ == "__main__":
    main()
