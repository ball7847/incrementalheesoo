#!/usr/bin/env python3
"""Source-bounded Pareto analysis: within one game, min target seconds and max final money.

Do not compare unachieved objectives as infinities. Do not rank Shark or TPT
wealth where policies end after different reset times or currencies are reset.
"""
import argparse
import json
from decimal import Decimal
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/"growth-models/native-browser-policy-portfolio.json"
OUT=ROOT/"growth-models/native-policy-pareto-frontier.json"


def require(cond,msg):
    if not cond: raise ValueError(msg)


def dominates(a,b):
    # both demonstrated target attainment within the SAME fixed source horizon
    require(a["goal_observed"] and b["goal_observed"],"uncensored goal required")
    ta,tb=Decimal(str(a["goal_at_seconds"])),Decimal(str(b["goal_at_seconds"]))
    wa,wb=Decimal(a["ending_money"]),Decimal(b["ending_money"])
    return ta<=tb and wa>=wb and (ta<tb or wa>wb)


def build():
    source=json.loads(SOURCE.read_text(encoding="utf-8"))
    require(source["schema_version"]==1 and source["game_count"]==4,"wrong original policy portfolio")
    require(source["policy_count"]==16 and source["strict_auto_balance_ready_count"]==0,
            "incomplete evidence or unsafe source")
    require(source["competing_goals_not_comparable_across_games"] is True,
            "mixed currency comparisons are disallowed")
    games=[]
    for g in source["games"]:
        game=g["game_id"]
        if game not in ("imr","dd"): continue
        unit,horizon=("Mass",100) if game=="imr" else ("Gold",600)
        require(g["currency_unit"]==unit and g["horizon_seconds"]==horizon,
                "mismatched same-currency objective horizon")
        achieved=[p for p in g["policy_rows"] if p["goal_observed"]]
        censored=[p["policy_id"] for p in g["policy_rows"] if not p["goal_observed"]]
        require(all(p["ending_money"] is not None for p in achieved),
                "same horizon final currency missing")
        require(sum(len(achieved) for _ in [0])==({"imr":5,"dd":3}[game]),
                "source policy cohort changed")
        rows=[]
        for row in achieved:
            enemies=[p["policy_id"] for p in achieved
                     if p["policy_id"]!=row["policy_id"] and dominates(p,row)]
            rows.append({
                "policy_id":row["policy_id"],
                "goal_at_seconds":row["goal_at_seconds"],
                "ending_money":row["ending_money"],
                "pareto_efficient_in_observed_policies":len(enemies)==0,
                "dominated_by":enemies,
            })
        efficient=[r["policy_id"] for r in rows if r["pareto_efficient_in_observed_policies"]]
        require(efficient==({"imr":["rank-muscler-5"],
                            "dd":["miner-one","miner-reinvest"]}[game]),"source frontier changed")
        games.append({
            "game_id":game,"source_commit":g["original_commit"],
            "source_file":"growth-models/native-browser-policy-portfolio.json",
            "goal_event":g["goal_event"],
            "goal_direction":"minimize seconds to native source objective",
            "money_unit":unit,"money_direction":"maximize ending balance at same horizon",
            "horizon_seconds":horizon,"goal_time_basis":"synthetic source game seconds",
            "tested_policy_count":g["tested_policy_count"],
            "achieved_count":len(achieved),"censored_policy_ids":censored,
            "excluded_censored_from_pareto":True,
            "frontier_policy_ids":efficient,"scored":rows,
            "complete_optimum_across_all_possible_policies":False,
            "automatic_balance_ready":False,
        })
    return {
        "schema_version":1,
        "scope":"only observed native Chromium 100s IMR Rank and 600s DD Dragon source policies",
        "games":games,"game_count":len(games),
        "source_policy_count":source["policy_count"],
        "censored_policy_count":sum(len(g["censored_policy_ids"]) for g in games),
        "cross_game_raw_money_comparison_allowed":False,
        "all_strategy_optimality_verified":False,
        "strict_auto_balance_ready_count":0,
    }


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check",action="store_true")
    p.add_argument("--write",action="store_true")
    p.add_argument("--game",choices=("imr","dd"))
    args=p.parse_args()
    result=build()
    if args.write: OUT.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    if args.check:
        require(OUT.is_file(),"missing frozen source Pareto reference")
        require(result==json.loads(OUT.read_text(encoding="utf-8")),"Pareto source evidence drift")
    if args.game: result={**result,"games":[g for g in result["games"] if g["game_id"]==args.game]}
    print(json.dumps(result,ensure_ascii=False,indent=2))


if __name__=="__main__":
    main()
