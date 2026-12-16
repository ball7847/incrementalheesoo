"""Run isolated PokeTree economy experiments: python -m integrations.poketree ..."""
import argparse
import json
from pathlib import Path
from .model import Model
from .simulation import Options, POLICIES, simulate, experiment


def main():
    parser=argparse.ArgumentParser(description="PokeTree source-pinned research simulator (no game changes)")
    parser.add_argument("--horizon",type=int,default=1800,help="Game seconds")
    parser.add_argument("--step",type=float,default=1.0,help="Game tick seconds, <=1")
    parser.add_argument("--policy",choices=POLICIES,default="balanced")
    parser.add_argument("--seed",type=int,default=0)
    parser.add_argument("--trials",type=int,default=1,help="Seeds per policy in portfolio mode")
    parser.add_argument("--portfolio",action="store_true",help="Compare idle/balanced/gate-aware")
    parser.add_argument("--output",type=Path,help="JSON report destination")
    args=parser.parse_args()
    m=Model()
    if args.portfolio:
        result=experiment(m,seeds=range(args.seed,args.seed+args.trials),horizon=args.horizon,step=args.step)
    else:
        if args.trials!=1:parser.error("--trials requires --portfolio")
        result=simulate(m,Options(horizon=args.horizon,step=args.step,seed=args.seed,policy=args.policy))
    data=json.dumps(result,ensure_ascii=False,indent=2,allow_nan=False)
    if args.output:
        args.output.parent.mkdir(parents=True,exist_ok=True)
        args.output.write_text(data+"\n",encoding="utf-8")
        print(str(args.output))
    else:print(data)


if __name__=="__main__":main()
