"""Finite paired milestone and layer prototype generator for synthetic games.

All thresholds, factors and prices are explicitly enumerated user inputs.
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

MAX_VARIANTS=12


def propose_milestone_layer_pair(spec):
    if not isinstance(spec,dict) or set(spec)!={"portfolio","pair"}:
        raise ValueError("Expected exact portfolio and milestone-layer pair options")
    base,pair=spec["portfolio"],spec["pair"]
    keys={"milestone_id","layer_id","currency","threshold_options",
          "multiplier_options","layer_cost_options"}
    if not isinstance(pair,dict) or set(pair)!=keys:
        raise ValueError("Explicit milestone/layer design choices required")
    scenario=base.get("scenario",{}) if isinstance(base,dict) else {}
    economy=scenario.get("economy",{})
    structure=scenario.get("structure",{})
    milestone_id,layer_id,currency=pair["milestone_id"],pair["layer_id"],pair["currency"]
    reserved=set(economy.get("currencies",{}))|set(economy.get("actions",{}))
    for items in structure.values():
        if isinstance(items,dict):reserved.update(items)
    if (not all(isinstance(x,str) and 0<len(x)<=100 for x in
                (milestone_id,layer_id,currency)) or
            len({milestone_id,layer_id})!=2 or
            milestone_id in reserved or layer_id in reserved or
            currency not in economy.get("currencies",{})):
        raise ValueError("Milestone/layer IDs must be new and use known currency")
    options=[pair["threshold_options"],pair["multiplier_options"],
             pair["layer_cost_options"]]
    if any(not isinstance(x,list) or not 1<=len(x)<=MAX_VARIANTS for x in options):
        raise ValueError("Design choices must be nonempty bounded arrays")
    count=1
    for x in options:count*=len(x)
    if count>MAX_VARIANTS:
        raise ValueError("Milestone-layer design exceeds 12 prototypes")
    variants=[];seen=set()
    for threshold,multiplier,cost in product(*options):
        trigger=amount(threshold)
        factor=amount(multiplier)
        if (not isinstance(cost,dict) or not cost or
                set(cost)-set(economy["currencies"]) or
                not trigger or factor<1):
            raise ValueError("Invalid declared threshold, factor, or layer price")
        parsed={k:str(amount(v)) for k,v in cost.items()}
        if not any(Decimal(v)>0 for v in parsed.values()):
            raise ValueError("Layer cost requires a positive value")
        milestone={"requires":[{"type":"currency_at_least","id":currency,
                                "value":str(trigger)}],
                   "effect":{"type":"production_multiplier",
                             "currency":currency,"factor":str(factor)}}
        layer={"requires":[{"type":"milestone_achieved","id":milestone_id}],
               "cost":parsed}
        key=json.dumps([milestone,layer],ensure_ascii=False,sort_keys=True)
        if key in seen:continue
        seen.add(key)
        variants.append({"id":f"milestone-layer-{len(variants)+1:03d}","changes":[
            {"group":"milestones","id":milestone_id,"definition":milestone},
            {"group":"layers","id":layer_id,"definition":layer},
        ]})
    if not variants:raise ValueError("No unique milestone-layer variants")
    portfolio=evaluate_design_portfolio({**deepcopy(base),"candidates":variants})
    selected=next((row for row in variants if row["id"]==portfolio["recommended_id"]),None)
    return {
        "status":"hypothetical_paired_milestone_layer_design",
        "candidate_count":len(variants),"declared_combinations":count,
        "candidate_definitions":variants,"portfolio_result":portfolio,
        "recommended_changes":deepcopy(selected["changes"]) if selected else None,
        "new_content_user_approved":False,
        "original_game_parity_verified":False,"automatic_balance_ready":False,
        "caveat":"Only explicit threshold/multiplier/price choices; no "
                 "source-game milestone pacing, reset retention or global "
                 "optimality inferred. Layer unlock is a purchase and "
                 "milestone production effect applies in its declared tick order.",
    }


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("specification",type=Path)
    parser.add_argument("--output",type=Path)
    args=parser.parse_args(argv)
    data=json.loads(args.specification.read_text(encoding="utf-8"),parse_float=Decimal)
    output=json.dumps(propose_milestone_layer_pair(data),default=_json_safe,
                      ensure_ascii=False,indent=2)+"\n"
    if args.output:args.output.write_text(output,encoding="utf-8")
    else:print(output,end="")

if __name__=="__main__":
    main()
