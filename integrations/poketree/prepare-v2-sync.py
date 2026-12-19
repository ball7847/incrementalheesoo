"""Prepare a review-only PokeTree rules PR from a independently verified v2 audit.

Only semantic rule changes create PR candidates; game SHA/hash-only changes
are NOT emitted. This never modifies the game or legacy v1 model.
"""
import argparse
import json
from pathlib import Path


SCHEMA = "poketree-rules-v2"


def semantic(snapshot):
    return {key: snapshot[key] for key in ("saveVersion", "balance", "species", "effects")}


def plan(snapshot_path, current_path, candidate_path):
    src = json.loads(Path(snapshot_path).read_text(encoding="utf-8"))
    if src.get("schema") != "poketree-snapshot-v2-audit":
        raise ValueError("Unsupported source audit")
    if src.get("status") != "research-only-not-python-parity":
        raise ValueError("Source audit must not claim full model equivalence")
    candidate = {"schema": SCHEMA, "source": src["source"], **semantic(src)}
    current_file = Path(current_path)
    if current_file.exists():
        current = json.loads(current_file.read_text(encoding="utf-8"))
        if current.get("schema") != SCHEMA:
            raise ValueError("Existing v2 reference uses unsupported schema")
        changed = semantic(current) != semantic(candidate)
        origin = current["source"].get("commit")
    else:
        changed = True
        origin = None
    if changed:
        target = Path(candidate_path)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(candidate, ensure_ascii=False, indent=2) + "\n",
                          encoding="utf-8")
    return {"changed": changed, "game_sha": src["source"]["commit"],
            "previous_sha": origin, "note": (
                "Validated v2 rules differ: REVIEW REQUIRED; never auto-merge"
                if changed else "No semantic rule differences; skipping PR")}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("audit")
    parser.add_argument("current")
    parser.add_argument("candidate")
    parser.add_argument("--github-output", type=Path)
    args = parser.parse_args()
    result = plan(args.audit, args.current, args.candidate)
    if args.github_output:
        with args.github_output.open("a", encoding="utf-8") as out:
            out.write(f"changed={str(result['changed']).lower()}\n")
            out.write(f"game_sha={result['game_sha']}\n")
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
