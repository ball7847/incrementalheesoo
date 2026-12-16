"""Diff validated generated snapshot and tracked reference; fail closed on source drift."""
import argparse
import json
import re
from pathlib import Path


def inspect(current, candidate):
    a=json.loads(Path(current).read_text(encoding="utf-8"))
    b=json.loads(Path(candidate).read_text(encoding="utf-8"))
    for label, item in (("current",a),("candidate",b)):
        sha=item["source"].get("commit","")
        if not isinstance(sha,str) or not re.fullmatch(r"[0-9a-f]{40}",sha):
            raise ValueError(f"{label}: invalid source commit SHA")
        if item["source"].get("repository")!="ball7847/poketreeincremental":
            raise ValueError(f"{label}: unexpected source repository")
    if a["source"].get("repository")!=b["source"].get("repository"):
        raise ValueError("Source repository changed")
    if a["schema"]!=b["schema"]:
        raise ValueError("Schema version changed")
    if a["source"]["logic_fingerprints"]!=b["source"]["logic_fingerprints"]:
        raise ValueError("Engine fingerprint changed: unsupported sync")
    x=dict(a);y=dict(b)
    xsource=dict(x["source"]);ysource=dict(y["source"])
    xsource.pop("commit",None);ysource.pop("commit",None)
    x["source"]=xsource;y["source"]=ysource
    return {"changed":x!=y,"metadata_only":x==y and a["source"]["commit"]!=b["source"]["commit"],
            "game_sha":b["source"]["commit"],"previous_sha":a["source"]["commit"],
            "old_species":len(a["species"]),"new_species":len(b["species"])}


def main():
    p=argparse.ArgumentParser()
    p.add_argument("current");p.add_argument("candidate")
    p.add_argument("--github-output",type=Path)
    p.add_argument("--report",type=Path)
    args=p.parse_args()
    value=inspect(args.current,args.candidate)
    result=json.dumps(value,ensure_ascii=False,indent=2)
    if args.report:
        args.report.write_text(result+"\n",encoding="utf-8")
    if args.github_output:
        with args.github_output.open("a",encoding="utf-8") as out:
            out.write("changed="+str(value["changed"]).lower()+"\n")
            out.write("game_sha="+value["game_sha"]+"\n")
    print(result)


if __name__=="__main__":main()
