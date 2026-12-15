"""Source-only analysis of separately executed Shark third Prestige originals.

Never converts missing third resets to guesses or promotes M2 to M3.
"""
from decimal import Decimal
from hashlib import sha256
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
PIN="7c4003568bc62e070cb35e612674efce9ee2ef90"
POLICIES=("buy-p1","save-shard")


def number(value):
    if value is None:
        return None
    out=Decimal(str(value))
    if not out.is_finite() or out<0:
        raise ValueError("Source timestamps must be finite and nonnegative")
    return out


def analyze(paths, *, root=ROOT, verify_original_bytes=False):
    if len(paths)!=2:
        raise ValueError("Both independent source policy artifacts must be provided")
    frozen=json.loads((Path(root)/"games/shark/second-prestige-7200s-summary.json").read_text(encoding="utf-8"))
    if frozen.get("version_id")!=PIN or frozen.get("source_files_sha256_checked")!=56:
        raise ValueError("Frozen first and second source pin is inconsistent")
    source={item["policy"]:item for item in frozen["policies"]}
    outputs={}
    declared={item['policy']:item for item in json.loads((Path(root)/'growth-models/shark-third-native-two-policy-results-20261214.json').read_text(encoding='utf-8'))['policies']}
    if set(declared)!=set(POLICIES):
        raise ValueError('Original frozen artifact registry is incomplete')
    for file in paths:
        payload=Path(file).read_bytes()
        data=json.loads(payload,parse_float=Decimal)
        if (data.get("game_id")!="shark" or data.get("version_id")!=PIN
                or data.get("source_sha256_files_checked")!=56
                or data.get("original_first_second_reverified") is not True
                or data.get("third_prestige_horizon_after_second_seconds")!=7200
                or data.get("normal_human_play_verified") is not False
                or data.get("automatic_balance_ready") is not False
                or data.get("model_level")!="M2"):
            raise ValueError("Third native source evidence scope changed")
        if len(data["policies"])!=1 or data["policies"][0]["policy"] not in POLICIES:
            raise ValueError("Expected one original source policy per independently run artifact")
        item=data["policies"][0]
        key=item["policy"]
        if verify_original_bytes and sha256(payload).hexdigest()!=declared[key]['original_source_result_sha256']:
            raise ValueError('Original third Prestige artifact SHA-256 does not match frozen source bytes')
        if key in outputs:
            raise ValueError("Duplicate source policy")
        second=number(item["secondReset"])
        first=number(item["firstReset"])
        benchmark=source[key]
        if first!=number(benchmark["firstReset"]) or second!=number(benchmark["secondReset"]):
            raise ValueError("Pinned first/second original UI reset milestone changed")
        third=number(item["thirdReset"])
        third_ready=number(item["thirdReadySinceSecondReset"])
        missing=item["thirdPrestigeMissingReason"]
        if third is None:
            if third_ready is not None or missing!="not_observed_within_7200_post_second_reset_game_seconds":
                raise ValueError("Missing third reset requires explicit right censor")
            elapsed=None
            if item["final"]["times"]!=2:
                raise ValueError("No third reset but original prestige count is not 2")
        else:
            if third_ready is None or missing is not None or not (second < third):
                raise ValueError("Third UI time or source readiness is inconsistent")
            elapsed=third-second
            if elapsed-third_ready != Decimal("0.1"):
                raise ValueError("Third native UI reset must follow original readiness by 0.1s")
            if item["thirdUI"] is None or item["thirdUI"]["after"]["times"]!=3 or item["final"]["times"]!=3:
                raise ValueError("Third original UI Prestige click and reset not confirmed")
            before=item["thirdUI"]["before"]
            after=item["thirdUI"]["after"]
            if int(before["times"])!=2 or int(after["lifetimeShards"])<=int(before["lifetimeShards"]):
                raise ValueError("Native third reset did not award a new Shard or count")
        outputs[key]={
            "policy":key,"first_UI_reset_seconds":first,"second_UI_reset_seconds":second,
            "third_UI_ready_since_second_seconds":third_ready,
            "third_UI_reset_seconds":third,"third_cycle_seconds":elapsed,
            "observation_horizon_since_second_seconds":Decimal(7200),
            "right_censored":third is None,
            "third_regular_purchase_actions":item["actions"]["third"],
            "third_midcycle_checkpoints":len(item["thirdCheckpoints"]),
            "source_trace_sha256":sha256(payload).hexdigest(),
        }
    if set(outputs)!=set(POLICIES):
        raise ValueError("One independent artifact required for each policy")
    buy,save=outputs["buy-p1"],outputs["save-shard"]
    if buy["third_cycle_seconds"] is not None and save["third_cycle_seconds"] is not None:
        delta=save["third_cycle_seconds"]-buy["third_cycle_seconds"]
        advantage_pct=delta/save["third_cycle_seconds"]*100
    else:
        delta=advantage_pct=None
    return {
        "game_id":"shark","source_commit":PIN,
        "source_evidence_level":"M2; pinned original HTML/Chromium, not E4/M3 promotion",
        "source_file_sha256_checked":56,
        "time_basis":"synthetic original 30fps game loop driven by scripted 10Hz actions",
        "policy_count":2,
        "policies":[outputs[key] for key in POLICIES],
        "buy_p1_cycle_advantage_seconds":delta,
        "buy_p1_cycle_advantage_pct_of_save":advantage_pct,
        "new_original_browser_policies_executed":2,
        "source_original_json_bytes_verified": bool(verify_original_bytes),
        "full_game_verified":False,
        "new_independent_M3_certification":False,
        "automatic_balance_ready":False,
    }


if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--buy-p1",required=True,type=Path)
    parser.add_argument("--save-shard",required=True,type=Path)
    parser.add_argument("--output",type=Path)
    parser.add_argument("--check",action="store_true")
    parser.add_argument("--verify-original-bytes",action="store_true",help="verify both original Chromium JSON files match frozen artifact SHA-256")
    args=parser.parse_args()
    result=analyze([args.buy_p1,args.save_shard],verify_original_bytes=args.verify_original_bytes)
    if args.check:
        assert result["policy_count"]==2
        assert result["full_game_verified"] is False
    if args.output:
        args.output.write_text(json.dumps(result,ensure_ascii=False,default=str,indent=2)+"\n",encoding="utf-8")
    print("SHARK_THIRD_NATIVE_POLICY_COMPARISON="+json.dumps({
        "cycle":[{"policy":x["policy"],"seconds":str(x["third_cycle_seconds"]) if x["third_cycle_seconds"] is not None else None,
                  "censored":x["right_censored"]} for x in result["policies"]],
        "advantage_seconds":str(result["buy_p1_cycle_advantage_seconds"]) if result["buy_p1_cycle_advantage_seconds"] is not None else None
    }))
