"""Source-only CE shop timing analysis across five original native DOM policies.

Conserves native 33ms scheduler and distinct partial source VM baseline.
Full original JSON authenticity is verified only when five source files passed.
"""
import argparse
from decimal import Decimal
from hashlib import sha256
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
PIN="5915cc2917923b8c7c5e646c5304a7ae9db3379f"
IDS=("cpu-first","base-first","cpu-only","base-only","no-buy")


def n(value):
    number=Decimal(str(value))
    if not number.is_finite() or number<0:
        raise ValueError("Invalid CE source Money or rate")
    return number


def analyze(*, source_files=None, root=ROOT):
    evidence=json.loads((Path(root)/"growth-models/ce-original-five-shop-policy-evidence-20261215.json").read_text())
    original_vm=json.loads((Path(root)/"games/ce/cpu-base-purchase-order-samples.json").read_text())
    if (evidence.get("source_commit")!=PIN or evidence.get("original_files_sha256_checked")!=13
            or evidence.get("original_browser_policies_verified")!=5
            or evidence.get("automatic_balance_ready") is not False
            or original_vm.get("version_id")!="1.1.37-web"):
        raise ValueError("CE original evidence or partial VM source contract invalid")
    entries={row["policy"]:row for row in evidence["policies"]}
    vms={row["policy"]:row for row in original_vm["scenarios"]}
    if set(entries)!=set(IDS) or set(vms)!=set(IDS):
        raise ValueError("Five CE original shop policies required")
    if source_files is not None and (not isinstance(source_files,dict) or set(source_files)!=set(IDS)):
        raise ValueError("Five independently captured original Chromium JSON files required")
    rows=[]
    for policy in IDS:
        row=entries[policy]
        vm=vms[policy]
        for field in ("cpu","base"):
            expected=vm["first"][field+"Bought"]
            if row[field+"Bought_ms"]!=expected:
                raise ValueError("CE original shop purchase milliseconds diverged from source VM")
        if (n(row["money"])!=n(vm["final"]["money"])
                or n(row["money_per_second"])!=n(vm["final"]["money_per_second"])
                or row["checkpoints"]!=49):
            raise ValueError("CE source browser money, rate or checkpoint count diverged")
        if source_files is not None:
            payload=Path(source_files[policy]).read_bytes()
            if sha256(payload).hexdigest()!=row["source_json_sha256"]:
                raise ValueError("CE original browser JSON source SHA-256 mismatch: "+policy)
            run=json.loads(payload)
            if (run.get("source_commit")!=PIN
                    or run.get("source_files_sha256_checked")!=13
                    or run.get("policy")!=policy
                    or run.get("original_ui_shop_and_program_clicks") is not True
                    or run.get("source_original_full_browser_executed") is not True
                    or run.get("automatic_balance_ready") is not False):
                raise ValueError("CE original browser provenance mismatch")
            trace=run["trace"]
            if (trace["first"]["cpuBought"]!=row["cpuBought_ms"]
                    or trace["first"]["baseBought"]!=row["baseBought_ms"]
                    or trace["final"]["money"]!=row["money"]
                    or trace["final"]["money_per_second"]!=row["money_per_second"]
                    or len(trace["checkpoints"])!=row["checkpoints"]
                    or len(trace["events"])!=row["event_count"]
                    or trace["final"]["elapsed_ms"]!=239976):
                raise ValueError("CE source native original UI trace diverged")
            purchases=[e for e in trace["events"] if e["type"]=="original-shop-ui"]
            programs=[e for e in trace["events"] if e["type"]=="original-program-ui"]
            if (not programs or len(purchases)!=(row["cpu_level"]+row["base_level"])
                    or trace["final"]["cpu_level"]!=row["cpu_level"]
                    or trace["final"]["base_level"]!=row["base_level"]):
                raise ValueError("Source shop HTML purchase or programme DOM events missing")
        rows.append({
            "policy":policy,
            "cpu_purchase_game_ms":row["cpuBought_ms"],
            "base_purchase_game_ms":row["baseBought_ms"],
            "final_money":n(row["money"]),
            "final_money_per_second":n(row["money_per_second"]),
            "cpu_level":row["cpu_level"],
            "base_level":row["base_level"],
            "source_json_sha256":row["source_json_sha256"],
            "original_source_artifact_id":row["artifact_id"]
        })
    by={row["policy"]:row for row in rows}
    early=by["cpu-first"]; late=by["base-first"]
    return {
        "game_id":"ce","source_commit":PIN,"source_original_browser_json_bytes_verified":source_files is not None,
        "observation_seconds":Decimal("239.976"),
        "policies":rows,"policy_count":5,
        "source_original_shop_purchase_timings_equal_partial_VM_count":5,
        "cpu_first_vs_base_first_final_money_delta":early["final_money"]-late["final_money"],
        "cpu_only_vs_no_buy_final_money_delta":by["cpu-only"]["final_money"]-by["no-buy"]["final_money"],
        "base_only_vs_no_buy_final_money_delta":by["base-only"]["final_money"]-by["no-buy"]["final_money"],
        "cpu_only_vs_no_buy_final_money_rate_ratio":by["cpu-only"]["final_money_per_second"]/by["no-buy"]["final_money_per_second"],
        "time_basis":"original full 33ms loop synthetic game seconds with original HTML UI actions",
        "full_game_verified":False,"new_M3_certifications":0,
        "automatic_balance_ready":False,"global_strategy_optimality_proven":False
    }


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--source-dir",type=Path,help="directory with all five original source Chromium JSON files")
    parser.add_argument("--output",type=Path)
    parser.add_argument("--check",action="store_true")
    args=parser.parse_args()
    files={policy:args.source_dir/f"ce-original-cpu-base-{policy}.json" for policy in IDS} if args.source_dir else None
    result=analyze(source_files=files)
    if args.check:
        assert result["policy_count"]==5
        assert result["cpu_first_vs_base_first_final_money_delta"]==Decimal("0.0300069")
        assert result["base_only_vs_no_buy_final_money_delta"]==Decimal("-0.0300000")
        assert result["cpu_only_vs_no_buy_final_money_rate_ratio"]==2
    content=json.dumps(result,default=str,ensure_ascii=False,indent=2)+"\n"
    if args.output:args.output.write_text(content,encoding="utf-8")
    print(content)
