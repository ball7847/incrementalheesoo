"""Adapt new 87-point original TPT Vue traces to shared currency-curve schema.

Reads actual original Chromium artifact, never generates synthetic original values.
"""
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
import json
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from balance.curve_observations import compare_curve
from balance.model import load_config

PIN="cec9198c8ce9a5c6d107179871cbe84fab92ae0d"
POLICIES=("buy-now","buy-at2","no-p11")
COUNTS={"buy-now":22,"buy-at2":29,"no-p11":36}


def from_original(path,policy):
    source_file=Path(path)
    raw=source_file.read_bytes()
    source=json.loads(raw,parse_float=Decimal)
    if (source.get("game_id")!="tpt" or source.get("source_commit")!=PIN
            or source.get("version_id")!="1.3.1"
            or source.get("original_source_Vue_UI_executed") is not True
            or source.get("original_source_reexecuted") is not True
            or source.get("automatic_balance_ready") is not False):
        raise ValueError("Not a pinned native TPT original browser trace")
    rows={p["policy"]:p for p in source["policies"]}
    if set(rows)!=set(POLICIES) or policy not in COUNTS:
        raise ValueError("Wrong source policy registry")
    row=rows[policy]
    if len(row["samples"])!=COUNTS[policy]:
        raise ValueError("Original source checkpoint count changed")
    expected_reset={"buy-now":Decimal("10.05"),"buy-at2":Decimal("12.05"),"no-p11":None}[policy]
    if row["clicked"] != expected_reset:
        raise ValueError("Original source second UI reset clock changed")
    traces=[]
    for item in row["samples"]:
        if item["phase"]!="after-actions":
            raise ValueError("Source timing phase mismatch")
        traces.append({
            "seconds":str(Decimal(str(item["seconds"]))),
            "phase":"post_actions_pre_production",
            "balances":{"points":item["points"],"p_points":item["p_points"]},
            "rates":{"points":item["rate"]}
        })
    return {
        "scenario":{
            "initial_state_id":"tpt-1.3.1-fresh-points10-before-first-p",
            "policy_id":f"tpt-original-ui-{policy}","time_unit":"game_seconds"
        },
        "source":{
            "kind":"external_original_runtime",
            "identifier":"original-TPT-1.3.1-new-Chromium-Vue-curve-87-checkpoints",
            "path":source_file.name,
            "declared_sha256":sha256(raw).hexdigest(),
            "pinned_source_commit":PIN,
        },
        "absolute_tolerances":{
            "balances":{"points":"1e-10","p_points":"0"},
            "rates":{"points":"0"},
        },
        "checkpoints":traces
    }


def validate_all_original(path):
    summary=[]
    for policy in POLICIES:
        original=from_original(path,policy)
        config=load_config(ROOT/f"balance/examples/tpt-p11-source-cache-{policy}.json")
        result=compare_curve(config,original,evidence_root=Path(path).resolve().parent)
        if not result["all_compared_fields_within_tolerance"]:
            raise AssertionError("Native original source curve mismatch for "+policy)
        if not result["original_source_bytes_sha_verified"]:
            raise AssertionError("Source curve evidence SHA was not verified")
        if result["checkpoints"]!=COUNTS[policy] or result["compared_numeric_fields"]!=3*COUNTS[policy]:
            raise AssertionError("Source numeric field count drift")
        summary.append({
            "policy":policy,"checkpoints":result["checkpoints"],
            "compared_numeric_fields":result["compared_numeric_fields"],
            "max_absolute_errors_by_currency":result["max_absolute_errors_by_currency"],
            "model_first_second_event_source_scoped":True,
            "original_source_sha_verified":True,
        })
    return {
        "source_commit":PIN,
        "original_browser_run_evidence":"pinned original Vue artifact, independently executed in CI",
        "reference_sha256":sha256(Path(path).read_bytes()).hexdigest(),
        "source_checkpoint_count":sum(s["checkpoints"] for s in summary),
        "compared_numeric_fields":sum(s["compared_numeric_fields"] for s in summary),
        "summary":summary,
        "full_game_verified":False,
        "new_M3_certification":False,
        "automatic_balance_ready":False,
    }


if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument("--trace",type=Path,default=Path("tpt-original-point-curve.json"))
    parser.add_argument("--output",type=Path)
    parser.add_argument("--check",action="store_true")
    args=parser.parse_args()
    output=validate_all_original(args.trace)
    if args.check and (output["source_checkpoint_count"]!=87 or output["compared_numeric_fields"]!=261):
        raise AssertionError("Original checkpoint population changed")
    if args.output:
        args.output.write_text(json.dumps(output,default=str,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print("TPT_GENERIC_CURVE_VERIFIED="+json.dumps({
        "checkpoints":output["source_checkpoint_count"],
        "numeric_checks":output["compared_numeric_fields"],
        "maximum_errors":{row["policy"]:str(row["max_absolute_errors_by_currency"]["balances"]["points"]) for row in output["summary"]},
        "original_sha_verified":True
    }))
