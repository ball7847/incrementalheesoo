"""Three measured Shark Prestige investment-timing strategies, source-bounded Pareto.

Compares the SAME third Prestige UI milestone, not a global strategy optimum.
Optional source files verify full SHA-256 bytes of all original Chromium traces.
"""
from decimal import Decimal
from hashlib import sha256
import argparse
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
PIN="7c4003568bc62e070cb35e612674efce9ee2ef90"


def number(text):
    value=Decimal(str(text))
    if not value.is_finite() or value<0:
        raise ValueError("Expected finite nonnegative original game metric")
    return value


def analyze(*, source_files=None, root=ROOT):
    original=json.loads((Path(root)/"growth-models/shark-third-native-two-policy-results-20261214.json").read_text())
    delayed=json.loads((Path(root)/"growth-models/shark-delayed-p1-original-third-source-20261215.json").read_text())
    if (original.get("source_commit")!=PIN or delayed.get("source_commit")!=PIN
            or original.get("source_files_sha256_checked")!=56
            or delayed.get("source_files_sha256_checked")!=56
            or original.get("automatic_balance_ready") is not False
            or delayed.get("automatic_balance_ready") is not False
            or delayed.get("source_native_browser_verified") is not True
            or delayed.get("new_E4_M3_certifications")!=0):
        raise ValueError("Pinned original native source evidence contract mismatched")
    entries={r["policy"]:r for r in original["policies"]}
    if set(entries)!={"buy-p1","save-shard"} or delayed["policy"]!="buy-after-second":
        raise ValueError("Expected three distinct official policy IDs")
    rows=[]
    for policy in ("buy-p1","buy-after-second","save-shard"):
        if policy=="buy-after-second":
            src=delayed
            first=number(src["first_UI_prestige_game_seconds"])
            second=number(src["second_UI_prestige_game_seconds"])
            third=number(src["third_UI_prestige_game_seconds"])
            cycle=number(src["third_cycle_game_seconds"])
            ready=number(src["third_UI_ready_since_second_game_seconds"])
            end=src["after_third_UI"]
            cost=number(src["delayed_p1_UI_buy_game_seconds"])
            if (cost-second)!=Decimal("0.1") or src["third_regular_purchases"]["su-p1-cost"]!=1:
                raise ValueError("Delayed p1 must be purchased once on original UI at second +0.1s")
            artifact_sha=src["source_original_result_sha256"]
            artifact=src["source_artifact_id"]
            expected_first_shard_time=Decimal("6387.1")
            expected_second_time=Decimal("12774.3")
        else:
            src=entries[policy]
            first=number(src["first_UI_reset_seconds"])
            second=number(src["second_UI_reset_seconds"])
            third=number(src["third_UI_reset_seconds"])
            cycle=number(src["third_UI_reset_since_second_seconds"])
            ready=number(src["third_UI_ready_since_second_seconds"])
            end=src["third_post_UI"]
            artifact_sha=src["original_source_result_sha256"]
            artifact=src["original_artifact_id"]
            expected_first_shard_time=Decimal("6387.1")
            expected_second_time=Decimal("8492.9" if policy=="buy-p1" else "12774.3")
        if (first!=expected_first_shard_time or second!=expected_second_time
                or third-second!=cycle or cycle-ready!=Decimal("0.1")
                or int(end["prestige_times"] if policy!="buy-after-second" else end["times"])!=3):
            raise ValueError(f"Original {policy} third Prestige event and source times inconsistent")
        balances = end["shards"]
        lifetime = end["lifetime_shards"] if policy!="buy-after-second" else end["lifetimeShards"]
        if number(lifetime)!=3 or number(balances)>3:
            raise ValueError("Third Shard reward metadata invalid")
        p1=number(end["p1"])
        if p1 != (0 if policy=="save-shard" else 1):
            raise ValueError("Original p1 upgrade level does not match policy")
        rows.append({
            "policy":policy,
            "first_UI_game_seconds":first,
            "second_UI_game_seconds":second,
            "third_UI_game_seconds":third,
            "third_cycle_game_seconds":cycle,
            "liquid_shards_after_third":number(balances),
            "p1_level_after_third":p1,
            "original_artifact_id":artifact,
            "original_json_sha256":artifact_sha
        })
    verified=False
    if source_files is not None:
        if not isinstance(source_files,dict) or set(source_files)!={r["policy"] for r in rows}:
            raise ValueError("Provide all three original browser JSON files")
        for row in rows:
            raw=Path(source_files[row["policy"]]).read_bytes()
            if sha256(raw).hexdigest()!=row["original_json_sha256"]:
                raise ValueError("Original "+row["policy"]+" JSON SHA-256 source mismatch")
            data=json.loads(raw)
            if data.get("version_id")!=PIN or len(data.get("policies",[]))!=1:
                raise ValueError("Unmatched original browser source identity")
            actual=data["policies"][0]
            if (actual["policy"]!=row["policy"]
                    or number(actual["thirdReset"])!=row["third_UI_game_seconds"]
                    or number(actual["secondReset"])!=row["second_UI_game_seconds"]
                    or actual["thirdUI"]["after"]["times"]!=3):
                raise ValueError("Original third Prestige actual UI payload mismatch")
            if row["policy"]=="buy-after-second":
                if number(actual["delayedP1BoughtAt"])-number(actual["secondReset"])!=Decimal("0.1"):
                    raise ValueError("Delayed native p1 purchase missing")
        verified=True
    nondominated=[]
    dominated_by={}
    for candidate in rows:
        dominators=[
            other["policy"] for other in rows
            if (other["policy"]!=candidate["policy"]
                and other["third_UI_game_seconds"]<=candidate["third_UI_game_seconds"]
                and other["liquid_shards_after_third"]>=candidate["liquid_shards_after_third"]
                and (other["third_UI_game_seconds"]<candidate["third_UI_game_seconds"]
                     or other["liquid_shards_after_third"]>candidate["liquid_shards_after_third"]))
        ]
        dominated_by[candidate["policy"]]=sorted(dominators)
        if not dominators:
            nondominated.append(candidate["policy"])
    early,late,save=rows
    return {
        "game_id":"shark","source_commit":PIN,
        "source_original_browser_evidence_verified":verified,
        "time_basis":"original source 30fps synthetic game loop with 10Hz scripted actions",
        "policies":rows,
        "nondominated_policy_names":nondominated,
        "dominated_by":dominated_by,
        "observed_policy_count":3,
        "early_vs_delayed_third_UI_game_seconds_saved":late["third_UI_game_seconds"]-early["third_UI_game_seconds"],
        "early_vs_delayed_liquid_shard_difference":early["liquid_shards_after_third"]-late["liquid_shards_after_third"],
        "delayed_vs_save_third_UI_game_seconds_saved":save["third_UI_game_seconds"]-late["third_UI_game_seconds"],
        "original_paths_only":True,
        "full_game_verified":False,
        "global_policy_optimality_proven":False,
        "new_E4_M3_certifications":0,
        "automatic_balance_ready":False,
    }


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--buy-p1",type=Path)
    parser.add_argument("--save-shard",type=Path)
    parser.add_argument("--buy-after-second",type=Path)
    parser.add_argument("--output",type=Path)
    parser.add_argument("--check",action="store_true")
    opts=parser.parse_args()
    paths=[opts.buy_p1,opts.save_shard,opts.buy_after_second]
    if any(value is not None for value in paths) and not all(value is not None for value in paths):
        parser.error("All three original source files required for source-byte validation")
    verified={
        "buy-p1":opts.buy_p1,"save-shard":opts.save_shard,
        "buy-after-second":opts.buy_after_second
    } if all(value is not None for value in paths) else None
    report=analyze(source_files=verified)
    if opts.check:
        assert report["nondominated_policy_names"]==["buy-p1","save-shard"]
        assert report["early_vs_delayed_third_UI_game_seconds_saved"]==Decimal("4281.4")
        assert report["early_vs_delayed_liquid_shard_difference"]==0
        assert report["delayed_vs_save_third_UI_game_seconds_saved"]==Decimal("4281.4")
    content=json.dumps(report,default=str,ensure_ascii=False,indent=2)+"\n"
    if opts.output:opts.output.write_text(content,encoding="utf-8")
    print(content)
