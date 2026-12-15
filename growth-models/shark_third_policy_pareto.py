"""Third-Prestige original policy frontier: elapsed time versus spendable Shards.

Strictly limited to source-observed options from frozen original Chromium runs.
Different objectives and units remain separate; no implicit value of a Shard.
"""
from decimal import Decimal
import argparse
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
PIN="7c4003568bc62e070cb35e612674efce9ee2ef90"
DEFAULT=ROOT/"growth-models/shark-third-native-two-policy-results-20261214.json"


def parse_decimal(value):
    if isinstance(value, bool):
        raise ValueError("Booleans are not numeric metrics")
    result=Decimal(str(value))
    if not result.is_finite() or result < 0:
        raise ValueError("Require finite nonnegative observed metric")
    return result


def pareto(rows):
    """A dominates B if it is no later AND holds no fewer liquid Shards."""
    if not rows:
        raise ValueError("At least one original policy required")
    seen=set()
    for row in rows:
        if row["policy"] in seen:
            raise ValueError("Duplicate original source policy")
        seen.add(row["policy"])
        if row["time_game_seconds"] < 0 or row["liquid_shards"] < 0:
            raise ValueError("Invalid original policy metric")
    frontier=[]
    for row in rows:
        if not any(
            (other["time_game_seconds"] <= row["time_game_seconds"]
             and other["liquid_shards"] >= row["liquid_shards"]
             and (other["time_game_seconds"] < row["time_game_seconds"]
                  or other["liquid_shards"] > row["liquid_shards"]))
            for other in rows if other is not row
        ):
            frontier.append(row)
    return sorted(frontier,key=lambda x:(x["time_game_seconds"],-x["liquid_shards"],x["policy"]))


def evaluate(path=DEFAULT):
    source=json.loads(Path(path).read_text(encoding="utf-8"))
    if (source.get("game_id")!="shark" or source.get("source_commit")!=PIN
            or source.get("source_files_sha256_checked")!=56
            or source.get("new_scoped_M3_certifications")!=0
            or source.get("automatic_balance_ready") is not False
            or len(source.get("policies",[]))!=2):
        raise ValueError("Not the pinned third-Prestige two-policy original record")
    rows=[]
    for entry in source["policies"]:
        name=entry["policy"]
        if name not in ("buy-p1","save-shard"):
            raise ValueError("Unknown frozen original policy")
        third=parse_decimal(entry["third_UI_reset_seconds"])
        second=parse_decimal(entry["second_UI_reset_seconds"])
        cycle=parse_decimal(entry["third_UI_reset_since_second_seconds"])
        if third-second!=cycle:
            raise ValueError("Second-to-third cycle arithmetic mismatch")
        if entry["third_post_UI"]["prestige_times"]!=3:
            raise ValueError("Third actual original UI reset not verified")
        liquid=parse_decimal(entry["third_post_UI"]["shards"])
        total=parse_decimal(entry["third_post_UI"]["lifetime_shards"])
        if total!=3 or liquid>total:
            raise ValueError("Shard liquidity and lifetime rewards inconsistent")
        rows.append({
            "policy":name,
            "time_game_seconds":third,
            "third_cycle_game_seconds":cycle,
            "liquid_shards":liquid,
            "lifetime_shards":total,
            "p1_level":parse_decimal(entry["third_post_UI"]["p1"]),
            "evidence_artifact_id":entry["original_artifact_id"]
        })
    frontier=pareto(rows)
    by_policy={x["policy"]:x for x in rows}
    if set(by_policy)!={"buy-p1","save-shard"}:
        raise ValueError("Frozen two independent original policy IDs required")
    buy,save=by_policy["buy-p1"],by_policy["save-shard"]
    return {
        "game_id":"shark","original_source_commit":PIN,
        "original_experiment":"official original Chromium 30fps source + scripted 10Hz UI, bounded three-Prestige policy path",
        "objectives":[
            {"field":"time_game_seconds","direction":"minimize","unit":"synthetic_game_seconds"},
            {"field":"liquid_shards","direction":"maximize","unit":"spendable_prestige_shards"}
        ],
        "policies":sorted(rows,key=lambda row:row["time_game_seconds"]),
        "nondominated_policy_ids":[row["policy"] for row in frontier],
        "nondominated_count":len(frontier),
        "difference_buy_p1_vs_save":{
            "game_seconds_earlier_at_third_UI":save["time_game_seconds"]-buy["time_game_seconds"],
            "fewer_liquid_shards":save["liquid_shards"]-buy["liquid_shards"],
            "third_cycle_seconds_saved":save["third_cycle_game_seconds"]-buy["third_cycle_game_seconds"],
        },
        "no_money_equivalent_assigned_to_shards":True,
        "full_game_verified":False,
        "globally_optimal_policy_proven":False,
        "automatic_balance_ready":False,
        "new_M3_certifications":0
    }


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--source",type=Path,default=DEFAULT)
    parser.add_argument("--output",type=Path)
    parser.add_argument("--check",action="store_true")
    args=parser.parse_args()
    result=evaluate(args.source)
    if args.check:
        assert set(result["nondominated_policy_ids"])=={"buy-p1","save-shard"}
        assert result["difference_buy_p1_vs_save"]["game_seconds_earlier_at_third_UI"]==Decimal("8562.8")
        assert result["difference_buy_p1_vs_save"]["fewer_liquid_shards"]==1
    content=json.dumps(result,ensure_ascii=False,default=str,indent=2)+"\n"
    if args.output:
        args.output.write_text(content,encoding="utf-8")
    print(content)


if __name__=="__main__":
    main()
