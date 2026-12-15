"""Generate bounded new-automation design candidates from explicit constraints.

No arbitrary price/time guesses or source-game mechanics are generated.
"""
import argparse
from copy import deepcopy
from decimal import Decimal
from itertools import product
import json
from pathlib import Path

from .model import amount
from .structural_design_portfolio import evaluate_design_portfolio
from .structural_scenario_cli import _json_safe

MAX_CHOICES=12


def propose_automation_design(spec):
    if not isinstance(spec,dict) or set(spec)!={"portfolio","automation"}:
        raise ValueError("Specify exact portfolio and automation design choices")
    base, design=spec["portfolio"], spec["automation"]
    allowed={"id","target","requires_options","interval_options",
             "cost_options","batch_options","spending","acquisition"}
    if not isinstance(design,dict) or set(design)!=allowed:
        raise ValueError("Automation design requires explicit choices")
    ident,target=design["id"],design["target"]
    scenario=base.get("scenario",{}) if isinstance(base,dict) else {}
    econ=scenario.get("economy",{})
    structure=scenario.get("structure",{})
    if (not isinstance(ident,str) or not ident or len(ident)>100 or
            not isinstance(target,str) or
            target not in econ.get("actions",{}) or
            ident in structure.get("automations",{}) or
            ident in econ.get("actions",{}) or ident in econ.get("currencies",{})):
        raise ValueError("New automation id must be unused and target existing action")
    acquisition,spending=design["acquisition"],design["spending"]
    if acquisition not in {"paid","free_unlock"} or spending not in {"sum","last","none"}:
        raise ValueError("Unsupported acquisition or spending")
    groups=[design["requires_options"],design["interval_options"],
            design["cost_options"],design["batch_options"]]
    if any(not isinstance(g,list) or not 1<=len(g)<=MAX_CHOICES for g in groups):
        raise ValueError("Automation choices must be nonempty bounded lists")
    n=1
    for group in groups:
        n*=len(group)
    if n>MAX_CHOICES:
        raise ValueError("Automation prototype grid exceeds 12 proposals")
    candidates=[]
    signatures=set()
    for requires,interval,cost,batch in product(*groups):
        if (not isinstance(requires,list) or not isinstance(cost,dict) or
                type(batch) is not int or not 1<=batch<=1000 or
                (acquisition=="paid" and not cost) or
                (acquisition=="free_unlock" and cost)):
            raise ValueError("Malformed automation choice")
        interval_value=amount(interval)
        if interval_value<=0:raise ValueError("Automation interval must be positive")
        costs={key:str(amount(value)) for key,value in cost.items()}
        if set(costs)-set(econ["currencies"]):
            raise ValueError("Automation cost references unknown currency")
        normalized={"requires":deepcopy(requires),"cost":costs,
                    "acquisition":acquisition,"operation":"purchase_action",
                    "target":target,"interval":str(interval_value),
                    "batch_limit":batch,"spending":spending}
        signature=json.dumps(normalized,ensure_ascii=False,sort_keys=True,default=str)
        if signature in signatures:continue
        signatures.add(signature)
        candidates.append({"id":f"auto-concept-{len(candidates)+1:03d}",
                           "changes":[{"group":"automations","id":ident,
                                       "definition":normalized}]})
    if not candidates:raise ValueError("No unique candidates")
    report=evaluate_design_portfolio({**deepcopy(base),"candidates":candidates})
    return {
        "status":"hypothetical_new_automation_prototypes",
        "requested_automation_id":ident,"target_action":target,
        "enumerated_count":n,"unique_candidate_count":len(candidates),
        "candidate_definitions":candidates,
        "portfolio_result":report,
        "recommended_definition":(
            next((c["changes"][0]["definition"] for c in candidates
                  if c["id"]==report["recommended_id"]),None)),
        "automatic_balance_ready":False,"new_content_user_approved":False,
        "original_game_parity_verified":False,
        "caveat":"Candidate definitions are created only from enumerated user "
                 "price/interval/requirement/batch choices. No source game "
                 "first-unlock timing or global optimum is inferred.",
    }


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("specification",type=Path)
    parser.add_argument("--output",type=Path)
    args=parser.parse_args(argv)
    source=json.loads(args.specification.read_text(encoding="utf-8"),parse_float=Decimal)
    output=json.dumps(propose_automation_design(source),default=_json_safe,
                      ensure_ascii=False,indent=2)+"\n"
    if args.output:args.output.write_text(output,encoding="utf-8")
    else:print(output,end="")

if __name__=="__main__":
    main()
