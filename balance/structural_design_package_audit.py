"""Replay an exported synthetic growth design from its own declared policies.

Replay cannot confer user approval, source parity or evidence provenance.
"""
import argparse
from decimal import Decimal
import json
from pathlib import Path
from .model import build_model, amount
from .structural_lifecycle import build_structure
from .automation_lifecycle_runtime import run_automation_lifecycle
from .structural_design_portfolio import _goals_for
from .structural_scenario_cli import _json_safe

MAX_POLICIES=4
MAX_EVALS=100000


def audit_exported_structure(payload):
    if (not isinstance(payload,dict) or payload.get("status")!="qualified_synthetic_design_export"
            or not isinstance(payload.get("package"),dict)):
        raise ValueError("Only a qualified synthetic package can be audited")
    package=payload["package"]
    required={"schema","scenario","content_changes","policies",
              "goal_observations","worst_policy_terminal_balance",
              "total_absolute_timing_error","evidence_scope",
              "source_game_provenance","original_game_parity_verified",
              "new_content_user_approved","automatically_applied"}
    if (set(package)!=required or package["schema"]!="synthetic_growth_structure_design_v1"
            or package["evidence_scope"]!="synthetic_model_run"
            or package["source_game_provenance"] is not None
            or any(package[k] is not False for k in
                   ("original_game_parity_verified","new_content_user_approved","automatically_applied"))
            or payload.get("applied") is not False or payload.get("user_approved") is not False):
        raise ValueError("Export scope/approval flags cannot be promoted")
    scenario=package["scenario"]
    if not isinstance(scenario,dict) or set(scenario)!={"economy","structure","duration","step"}:
        raise ValueError("Scenario schema mismatch")
    model=build_model(scenario["economy"])
    structure=build_structure(scenario["structure"],currencies=list(model.currencies),
                              actions=list(model.actions))
    policies=package["policies"]
    goals=package["goal_observations"]
    if (not isinstance(policies,list) or not 1<=len(policies)<=MAX_POLICIES or
            not isinstance(goals,list) or not goals):
        raise ValueError("Bounded policies and goals required")
    horizon,step=amount(scenario["duration"]),amount(scenario["step"])
    if not step or horizon%step or horizon/step>100000000:
        raise ValueError("Replay horizon exceeds supported limit")
    all_times=[]
    result_rows=[]
    observed_errors=[]
    for policy in policies:
        if not isinstance(policy,dict) or "id" not in policy:
            raise ValueError("Invalid declared policy")
        run=run_automation_lifecycle(
            model,structure,scenario["duration"],scenario["step"],
            auto_purchase=policy["auto_purchase"],auto_activate=policy["auto_activate"],
            manual_action_schedule=policy["manual_action_schedule"],
            reset_schedule=policy["reset_schedule"],
            automatic_reset_policy=policy.get("automatic_reset_policy",[]),
            speed_upgrade_schedule=policy.get("speed_upgrade_schedule",[]),
            accelerated=True,max_ticks=int(horizon/step),
            max_evaluations=MAX_EVALS)
        policy_goals=[g for g in goals if g["policy_id"]==policy["id"]]
        if not policy_goals:raise ValueError("Each policy needs goal observations")
        definitions=[{"type":g["type"],"id":g["id"],
                      "occurrence":g["occurrence"],"target":amount(g["target"]),
                      "tolerance":amount(g["tolerance"])} for g in policy_goals]
        fresh=_goals_for(run["events"],definitions,scenario)
        for a,b in zip(policy_goals,fresh):
            match=(a["observed"]==b["observed"] and
                   a["absolute_error"]==b["absolute_error"] and
                   a["qualified"]==b["qualified"])
            if not match:observed_errors.append({
                "policy_id":policy["id"],"type":a["type"],"id":a["id"],
                "original_observed":a["observed"],"replayed_observed":b["observed"]})
        all_times.extend(g["absolute_error"] for g in fresh)
        result_rows.append({
            "policy_id":policy["id"],"terminal_balances":run["state"]["balances"],
            "reset_counts":run["reset_counts"],"events":len(run["events"]),
            "tick_evaluations":run["tick_evaluations"],
        })
    original_errors=sum((amount(v) for v in all_times),Decimal(0))
    target_error=amount(package["total_absolute_timing_error"])
    errors_match=original_errors==target_error
    matching=not observed_errors and errors_match
    return {
        "status":"synthetic_design_replay_match" if matching else "synthetic_design_replay_mismatch",
        "matched":matching,"policy_runs":result_rows,"mismatched_goals":observed_errors,
        "claimed_goal_error":target_error,"replayed_goal_error":original_errors,
        "original_game_parity_verified":False,"user_approved":False,
        "applied":False,"automatic_balance_ready":False,
        "caveat":"Independent replay of the same synthetic model and policies; "
                 "not independent original-game measurements, real-time "
                 "completion predictions, or approval to apply new game content.",
    }


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package",type=Path)
    parser.add_argument("--output",type=Path)
    args=parser.parse_args(argv)
    data=json.loads(args.package.read_text(encoding="utf-8"),parse_float=Decimal)
    result=json.dumps(audit_exported_structure(data),default=_json_safe,
                      ensure_ascii=False,indent=2)+"\n"
    if args.output:args.output.write_text(result,encoding="utf-8")
    else:print(result,end="")

if __name__=="__main__":main()
