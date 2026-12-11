#!/usr/bin/env python3
"""Look up verified limited design examples; never extrapolate or fit user game numbers."""
import argparse
import json
from pathlib import Path

INDEX = Path(__file__).with_name("design-pattern-evidence.json")


def lookup(index, *, game=None, pattern_id=None, require_automatic_ready=False):
    if index["automatic_balance_ready"] or index["independent_normal_play_reference"]:
        raise ValueError("unexpected evidence scope or corrupt source index")
    if index["cross_game_raw_currency_ranking_allowed"]:
        raise ValueError("cross-game currency rankings are prohibited")
    if require_automatic_ready:
        raise ValueError("no patterns certified for automatic balance; M3 evidence required")
    patterns = index["patterns"]
    if game is not None:
        if game not in {p["game_id"] for p in patterns}:
            raise ValueError("unknown or unverified game")
        patterns = [p for p in patterns if p["game_id"] == game]
    if pattern_id is not None:
        patterns = [p for p in patterns if p["id"] == pattern_id]
        if not patterns:
            raise ValueError("no observed pattern matches requested id/game")
    for p in patterns:
        if p["model_level"] not in ("M1", "M2") or not p.get("source_artifacts") or not p["limits"]:
            raise ValueError("missing verified scope or source")
    return {"derived_only": True, "automatic_balance_ready": False,
            "selected_count": len(patterns), "patterns": patterns,
            "disclaimer": "Source-native partial models; no M3/browser reference; cannot certify numeric balances."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--game", choices=["ad", "ce", "dd", "imr", "shark", "tpt"])
    parser.add_argument("--pattern")
    parser.add_argument("--require-automatic-ready", action="store_true")
    args = parser.parse_args()
    index = json.loads(INDEX.read_text(encoding="utf-8"))
    try:
        result = lookup(index, game=args.game, pattern_id=args.pattern,
                        require_automatic_ready=args.require_automatic_ready)
    except ValueError as e:
        parser.error(str(e))
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
