"""Export a validated synthetic growth design recommendation as read-only JSON.

This creates no file unless the CLI's --output is explicitly used, and never
modifies an original game or changes user-approved rules.
"""
import argparse
from copy import deepcopy
from decimal import Decimal
import json
from pathlib import Path

from .structural_design_portfolio import evaluate_design_portfolio
from .structural_scenario_cli import _json_safe


def export_structural_design(spec):
    if (not isinstance(spec,dict) or set(spec) not in
            ({"portfolio"},{"portfolio","selected_id"}) or
            not isinstance(spec["portfolio"],dict)):
        raise ValueError("Expected portfolio and optional selected_id")
    report=evaluate_design_portfolio(spec["portfolio"])
    selected=spec.get("selected_id",report["recommended_id"])
    if selected is not None and (not isinstance(selected,str) or selected not in
                                   {"baseline",*(row["id"] for row in report["candidate_results"])}):
        raise ValueError("Unknown explicit design candidate")
    match=next((row for row in [report["baseline"],*report["candidate_results"]]
                if row["id"]==selected),None)
    if match is None or not match["qualified"]:
        return {
            "status":"no_qualified_design_export",
            "selected_id":selected,"package":None,
            "observed_candidate_count":len(report["candidate_results"])+1,
            "original_game_parity_verified":False,
            "user_approved":False,"applied":False,
        }
    base=spec["portfolio"]["scenario"]
    if selected=="baseline":
        scenario=deepcopy(base)
    else:
        from .structural_design_portfolio import _apply
        scenario=_apply(base,match["changes"])
    goals=[]
    for policy_id,row in match["policies"].items():
        for goal in row["goal_observations"]:
            goals.append({"policy_id":policy_id,"type":goal["type"],"id":goal["id"],
                          "occurrence":goal["occurrence"],"target":goal["target"],
                          "tolerance":goal["tolerance"],"observed":goal["observed"],
                          "absolute_error":goal["absolute_error"],
                          "qualified":goal["qualified"]})
    return {
        "status":"qualified_synthetic_design_export",
        "selected_id":selected,
        "package":{
            "schema":"synthetic_growth_structure_design_v1",
            "scenario":scenario,
            "content_changes":deepcopy(match["changes"]),
            "policies":deepcopy(report["policies"]),
            "goal_observations":goals,
            "worst_policy_terminal_balance":match["worst_policy_terminal_balance"],
            "total_absolute_timing_error":match["total_absolute_timing_error"],
            "evidence_scope":"synthetic_model_run",
            "source_game_provenance":None,
            "original_game_parity_verified":False,
            "new_content_user_approved":False,
            "automatically_applied":False,
        },
        "observed_candidate_count":len(report["candidate_results"])+1,
        "original_game_parity_verified":False,
        "user_approved":False,"applied":False,
        "caveat":"Export-only, limited user-declared candidates and synthetic "
                 "runtime. The chosen structure has not been implemented "
                 "inside any source/user game, nor approved by a user.",
    }


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("specification",type=Path)
    p.add_argument("--output",type=Path)
    args=p.parse_args(argv)
    raw=json.loads(args.specification.read_text(encoding="utf-8"),parse_float=Decimal)
    data=json.dumps(export_structural_design(raw),default=_json_safe,
                    ensure_ascii=False,indent=2)+"\n"
    if args.output:args.output.write_text(data,encoding="utf-8")
    else:print(data,end="")

if __name__=="__main__":main()
