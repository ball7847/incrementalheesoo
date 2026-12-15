"""Bounded prestige reward-curve candidates, evaluated as structural edits."""
import argparse
from copy import deepcopy
from decimal import Decimal
from itertools import product
import json
from pathlib import Path

from .model import amount
from .structural_design_portfolio import evaluate_design_portfolio
from .structural_scenario_cli import _json_safe


def propose_reset_reward_curves(spec):
    if not isinstance(spec,dict) or set(spec)!={"portfolio","design"}:
        raise ValueError("Expected exact portfolio and reset reward design")
    portfolio,design=spec["portfolio"],spec["design"]
    if (not isinstance(design,dict) or set(design)!={
        "reset_id","source_currency","divisor_options","power_options",
        "minimum_options"}):
        raise ValueError("Provide explicit reset reward curve choices")
    resets=portfolio.get("scenario",{}).get("structure",{}).get("resets",{})
    ident,source=design["reset_id"],design["source_currency"]
    if ident not in resets or source not in resets[ident].get("reset_currencies",[]):
        raise ValueError("Reset and its pre-reset source currency must exist")
    groups=[design["divisor_options"],design["power_options"],design["minimum_options"]]
    if any(not isinstance(g,list) or not 1<=len(g)<=12 for g in groups):
        raise ValueError("Curve parameters need bounded choices")
    combinations=1
    for g in groups:combinations*=len(g)
    if combinations>12:raise ValueError("Reward curve grid exceeds 12")
    rows=[];signatures=set()
    for divisor,power,minimum in product(*groups):
        d,m=amount(divisor),amount(minimum)
        if d==0 or type(power) is not int or not 1<=power<=4 or m!=m.to_integral_value():
            raise ValueError("Invalid reward curve option")
        definition=deepcopy(resets[ident])
        definition.pop("reward_amount",None)
        definition["reward_formula"]={
            "type":"floor_scaled_power","source_currency":source,
            "divisor":str(d),"power":power,"minimum":str(m)}
        signature=json.dumps(definition,ensure_ascii=False,sort_keys=True)
        if signature in signatures:continue
        signatures.add(signature)
        rows.append({"id":f"reward-curve-{len(rows)+1:03d}",
                     "changes":[{"group":"resets","id":ident,"definition":definition}]})
    report=evaluate_design_portfolio({**deepcopy(portfolio),"candidates":rows})
    selected=next((x for x in rows if x["id"]==report["recommended_id"]),None)
    return {
        "status":"synthetic_prestige_reward_curve_search",
        "enumerated_count":combinations,"candidate_count":len(rows),
        "candidate_definitions":rows,"portfolio_result":report,
        "recommended_formula":selected["changes"][0]["definition"]["reward_formula"]
                              if selected else None,
        "new_content_user_approved":False,"original_game_parity_verified":False,
        "automatic_balance_ready":False,
        "caveat":"Only declared divisor/power/minimum values on a synthetic "
                 "pre-reset balance. No source-game prestige formula inferred.",
    }


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("specification",type=Path)
    p.add_argument("--output",type=Path)
    args=p.parse_args(argv)
    raw=json.loads(args.specification.read_text(encoding="utf-8"),parse_float=Decimal)
    out=json.dumps(propose_reset_reward_curves(raw),default=_json_safe,
                   ensure_ascii=False,indent=2)+"\n"
    if args.output:args.output.write_text(out,encoding="utf-8")
    else:print(out,end="")

if __name__=="__main__":main()
