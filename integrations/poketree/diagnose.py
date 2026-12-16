"""Run a small read-only reproducible PokeTree cohort and publish reports."""
import argparse
import json
from pathlib import Path
from .model import Model
from .reporting import cohort_report,markdown_report
from .simulation import experiment, POLICIES


def main():
    p=argparse.ArgumentParser(description="PokeTree policy and capture diagnostics (synthetic)")
    p.add_argument("--horizon",type=int,default=1800)
    p.add_argument("--trials",type=int,default=8)
    p.add_argument("--seed-start",type=int,default=0)
    p.add_argument("--out",type=Path,default=Path("/tmp/poketree-research"))
    p.add_argument("--policies",nargs="+",choices=POLICIES,default=["idle","balanced","gate-aware"])
    args=p.parse_args()
    if not 1<=args.trials<=20 or args.trials*len(args.policies)>60:p.error("1..20 trials per policy (60 total maximum)")
    m=Model()
    raw=experiment(m,policies=tuple(args.policies),seeds=range(args.seed_start,args.seed_start+args.trials),horizon=args.horizon)
    analyzed=cohort_report(raw,m)
    args.out.mkdir(parents=True,exist_ok=True)
    (args.out/"cohort.json").write_text(json.dumps(raw,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    (args.out/"diagnostics.json").write_text(json.dumps(analyzed,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    (args.out/"diagnostics.md").write_text(markdown_report(analyzed),encoding="utf-8")
    print(json.dumps({"paths":[str(args.out/f) for f in ("cohort.json","diagnostics.json","diagnostics.md")],
                      "structural_gate_audit":analyzed["dependency_audit"]["all_open"],
                      "source_sha":m.config["source"]["commit"]},ensure_ascii=False))


if __name__=="__main__":main()
