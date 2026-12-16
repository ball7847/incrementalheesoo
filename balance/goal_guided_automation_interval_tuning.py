"""Tune an existing automation's declared execution interval against pacing goals.

No new automation or original-game scheduler is inferred. Every explicit
positive on-tick interval is evaluated with the same synthetic policies.
"""
import argparse
from copy import deepcopy
from decimal import Decimal
import json
from pathlib import Path

from .model import amount
from .structural_design_portfolio import evaluate_design_portfolio
from .goal_guided_design_brief import _observations, PORTFOLIO_FIELDS
from .structural_scenario_cli import _json_safe


def tune_automation_execution_interval(spec):
    if not isinstance(spec,dict) or set(spec)!={"portfolio","tuning"}:
        raise ValueError("Expected portfolio and automation interval tuning")
    portfolio, tuning=spec["portfolio"],spec["tuning"]
    if (not isinstance(portfolio,dict)
            or not {"scenario","policies","goals","terminal_currency"}<=set(portfolio)
            or set(portfolio)-PORTFOLIO_FIELDS):
        raise ValueError("Expected a candidate-free declared synthetic portfolio")
    if (not isinstance(tuning,dict) or set(tuning)!={"automation_id","intervals"}
            or not isinstance(tuning["automation_id"],str) or not tuning["automation_id"]
            or not isinstance(tuning["intervals"],list)
            or not 1<=len(tuning["intervals"])<=12):
        raise ValueError("Declare one automation and 1..12 candidate intervals")
    scenario=portfolio.get("scenario")
    if (not isinstance(scenario,dict)
            or not isinstance(scenario.get("structure"),dict)
            or not isinstance(scenario["structure"].get("automations"),dict)
            or tuning["automation_id"] not in scenario["structure"]["automations"]):
        raise ValueError("Automation must already exist in the declared structure")
    ident=tuning["automation_id"]
    original=scenario["structure"]["automations"][ident]
    if not isinstance(original,dict) or "interval" not in original:
        raise ValueError("Expected an explicitly timed existing automation")
    baseline=amount(original["interval"])
    step=amount(scenario["step"])
    if baseline<=0 or step<=0:
        raise ValueError("Missing positive base interval and model step")
    values=[amount(value) for value in tuning["intervals"]]
    if (len(set(values))!=len(values)
            or any(value<=0 or value%step for value in values)):
        raise ValueError("Intervals must be distinct, positive, and divisible by step")
    candidates=[]
    for index,value in enumerate(values,1):
        if value==baseline:
            continue
        definition=deepcopy(original)
        definition["interval"]=str(value)
        candidates.append({"id":"interval_"+str(index),"changes":[{
            "group":"automations","id":ident,"definition":definition}]})
    if not candidates:
        raise ValueError("No candidate differs from the original interval")
    report=evaluate_design_portfolio({**deepcopy(portfolio),
                                     "candidates":candidates,"ablate":False})
    reference={row["id"]:Decimal(str(row["changes"][0]["definition"]["interval"]))
               for row in report["candidate_results"]}
    rows=[]
    for cand in [report["baseline"],*report["candidate_results"]]:
        stages={
            name:(policy["automation_lifecycle_stages"].get(ident)
                  if policy["status"]=="executed" else None)
            for name,policy in cand["policies"].items()
        }
        observations=_observations(cand)
        rows.append({
            "candidate_id":cand["id"],
            "automation_interval_game_seconds":reference.get(cand["id"],baseline),
            "qualified":cand["qualified"],
            "pareto_front":cand["pareto_front"],
            "total_absolute_timing_error":cand["total_absolute_timing_error"],
            "worst_policy_terminal_balance":cand["worst_policy_terminal_balance"],
            "goals":observations,
            "policy_statuses":{name:policy["status"] for name,policy in cand["policies"].items()},
            "automation_stages_by_policy":stages,
        })
    observed=[r for r in rows if r["total_absolute_timing_error"] is not None]
    closest=(min(observed,key=lambda r:(r["total_absolute_timing_error"],
                                      r["candidate_id"]!="baseline",
                                      r["candidate_id"]))["candidate_id"] if observed else None)
    return {
        "status":"qualified_interval_candidate" if report["recommended_id"] is not None
                 else "no_qualified_interval_candidate",
        "automation_id":ident,
        "baseline_interval_game_seconds":baseline,
        "candidate_intervals_game_seconds":values,
        "rows":rows,
        "recommended_id":report["recommended_id"],
        "closest_fully_observed_id":closest,
        "recommended_scenario":report["recommended_scenario"],
        "source_clock_mapping_performed":False,
        "original_game_parity_verified":False,
        "automatic_balance_ready":False,
        "user_approved":False,"applied":False,
        "caveat":(
            "Only one existing synthetic automation interval varies, "
            "with explicitly enumerated on-tick positive candidates. "
            "Every policy and goal is re-simulated, including unlock, "
            "acquisition, activation and actual success timing when observed. "
            "Source-native tick phases and real wall time are not converted "
            "into this interval, and no design is applied or approved."
        ),
    }


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("specification",type=Path)
    p.add_argument("--output",type=Path)
    args=p.parse_args(argv)
    src=json.loads(args.specification.read_text(encoding="utf-8"),parse_float=Decimal)
    value=json.dumps(tune_automation_execution_interval(src),default=_json_safe,
                     ensure_ascii=False,indent=2)+"\n"
    if args.output:
        args.output.write_text(value,encoding="utf-8")
    else:
        print(value,end="")


if __name__=="__main__":
    main()
