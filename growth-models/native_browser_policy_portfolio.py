#!/usr/bin/env python3
"""Build a typed, *within-game only* portfolio from genuine native browser policies.

A source-native browser observation is not automatically a verified full game.
The resulting index never compares Fish, Points, Mass or Gold as equal units,
and does not merge source-input synthetic time with human elapsed time.
"""
import argparse
import json
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "growth-models/native-browser-policy-portfolio.json"

SOURCES = {
    "shark": "games/shark/second-prestige-browser-summary.json",
    "tpt": "games/tpt/tpt-native-ui-two-prestige-summary.json",
    "imr": "games/imr/rank-muscler-dom-100s-summary.json",
    "dd": "games/dd/fresh-miner-dragon-600s-summary.json",
}
EXPECT = {
    "shark": ("7c4003568bc62e070cb35e612674efce9ee2ef90", 2),
    "tpt": ("cec9198c8ce9a5c6d107179871cbe84fab92ae0d", 3),
    "imr": ("be018c7d0864c3a9710724ee287075b9a479a822", 6),
    "dd": ("0ed545495bc779077a41832b24b164e6d85eeaa1", 5),
}


def require(cond, msg):
    if not cond:
        raise ValueError(msg)


def data_for(game):
    file = ROOT / SOURCES[game]
    require(file.is_file(), f"missing source {file}")
    value = json.loads(file.read_text(encoding="utf-8"))
    version = value.get("version_id", value.get("source_commit"))
    target, number = EXPECT[game]
    require(value["game_id"] == game, f"wrong game source {game}")
    require(version == target, f"wrong original pinned SHA {game}")
    require(len(value["policies"]) == number, f"incomplete policies {game}")
    require(value["automatic_balance_ready"] is False, f"unsafe source status {game}")
    return value


def record(policy, seconds, horizon, money=None, income=None, secondary=None):
    require(seconds is None or 0 <= seconds <= horizon,
            "goal time outside observation horizon")
    require(money is None or isinstance(money, str), "decimal money string required")
    return {
        "policy_id": policy,
        "goal_observed": seconds is not None,
        "goal_at_seconds": seconds,
        "right_censored_at_seconds": horizon if seconds is None else None,
        "ending_money": money,
        "ending_income_per_second": income,
        "ending_secondary_currency": secondary,
    }


def build():
    shark, tpt, imr, dd = (data_for(x) for x in ("shark", "tpt", "imr", "dd"))
    require(shark["source_files_sha256_checked"] == 56, "Shark source file count drift")
    require(shark["after_first_prestige_horizon_seconds"] == 3600, "Shark observation time drift")
    require(tpt["source_match_count"] == 13, "TPT deployment/source exception concealed")
    require(tpt["source_exception"][0]["path"] == "index.html", "TPT mismatch path changed")
    require(tpt["original_html_vue_interface"] is True, "TPT source UI not confirmed")
    require(imr["source_files_sha256_checked"] == 46 and imr["policy_snapshot_count"] == 600,
            "IMR source and policy snapshots incomplete")
    require(dd["original_git_files_checked"] == 22
            and dd["matching_deployed_sha256"] == 20
            and [x["path"] for x in dd["source_deployment_conflicts"]] == ["index.html", "scripts/script.js"],
            "DD deployment/source 2-file exceptions concealed")

    shark_rows = []
    for row in shark["policies"]:
        require(row["firstReady"] == 6387 and row["firstReset"] == 6387.1,
                "Shark first source prestige not the same")
        when = row["secondReadySinceFirstReset"]
        if when is None:
            require(row["secondPrestigeMissingReason"] == "not_observed_within_3600_post_reset_game_seconds",
                    "Shark censored event mislabeled")
        else:
            require(row["secondReset"] is not None
                    and abs((row["secondReset"] - row["firstReset"]) - (when + 0.1)) < 1e-8,
                    "Shark native second Prestige UI reset mismatch")
        shark_rows.append(record(row["policy"], when, 3600))
    require({x["policy_id"] for x in shark_rows} == {"save-shard", "buy-p1"},
            "unexpected Shark source investment cohort")

    tpt_rows = []
    for row in tpt["policies"]:
        require(row["readyAt"] == row["secondClickedAt"],
                "TPT source goal eligible but second native UI reset missing")
        tpt_rows.append(record(row["policy"], row["secondClickedAt"], 25))
    require({x["goal_at_seconds"] for x in tpt_rows} == {10.05, 12.05, None},
            "TPT original source event changed")

    imr_rows = []
    for row in imr["policies"]:
        require(row["snapshot_count"] == 100 and row["final"]["seconds"] == 100,
                "IMR 100s source policy incomplete")
        require(row["counts"]["muscler"] == int(row["final"]["muscler"]),
                "IMR native purchase count mismatch")
        imr_rows.append(record(row["policy"], row["rankBoughtAt"], 100,
                               row["final"]["mass"], row["final"]["massPerSecond"]))
    require(imr_rows[0]["goal_at_seconds"] is None, "IMR idle reference falsely reset")

    dd_rows = []
    for row in dd["policies"]:
        require(row["checkpoint_count"] == 600 and row["final"]["seconds"] == 600,
                "DD source horizon missing")
        require(row["firstDragon"] is None or row["final"]["unlocks"] >= 1,
                "DD Dragon unlocked without original native unlock state")
        dd_rows.append(record(row["policy"], row["firstDragon"], 600,
                              row["final"]["gold"], row["final"]["goldPerSecond"],
                              row["final"]["fire"]))
    require([x["goal_at_seconds"] for x in dd_rows] == [None, None, 120, 166, 165],
            "DD fixed source policy objective timings changed")

    entries = [
        ("shark", shark_rows, "second Prestige gate after first original UI reset",
         "prestige gate reached, reset executes 0.1s later", None, "M2",
         "all 56 pinned files match original deployed source",
         3600),
        ("tpt", tpt_rows, "second Prestige native Vue UI reset",
         "10.05s/12.05s source-native 50ms gate", None, "M3 scoped",
         "13 of 14 source files match deployed; original index.html differs",
         25),
        ("imr", imr_rows, "first Rank HTML click",
         "20Hz original Chromium source native DOM purchases", "Mass", "M2",
         "all 46 source files match deployed",
         100),
        ("dd", dd_rows, "first Dragon native unlock DOM click",
         "150ms and 500ms original timers, one manual Gold click/s", "Gold", "M2",
         "20 of 22 deployed files match; original index.html and script.js differ",
         600),
    ]
    games = []
    for game, rows, goal, detail, unit, maturity, source_provenance, horizon in entries:
        reaching = [x for x in rows if x["goal_observed"]]
        fastest = min(reaching, key=lambda x: x["goal_at_seconds"]) if reaching else None
        has_money = all(x["ending_money"] is not None for x in rows)
        richest = max(rows, key=lambda x: Decimal(x["ending_money"])) if has_money else None
        games.append({
            "game_id": game,
            "original_commit": EXPECT[game][0],
            "native_browser_source": SOURCES[game],
            "source_status": source_provenance,
            "goal_event": goal,
            "goal_time_detail": detail,
            "horizon_seconds": horizon,
            "goal_time_basis": "synthetic game seconds (not real human wall time)",
            "currency_unit": unit,
            "evidence_level": maturity,
            "tested_policy_count": len(rows),
            "first_goal_within_tested_policies": (
                {"policy_id": fastest["policy_id"], "goal_at_seconds": fastest["goal_at_seconds"]}
                if fastest else None
            ),
            "highest_ending_money_within_tested_policies": (
                {"policy_id": richest["policy_id"], "balance": richest["ending_money"],
                 "unit": unit, "horizon_seconds": horizon}
                if richest else None
            ),
            "policy_rows": rows,
            "automatic_balance_ready": False,
        })
    return {
        "schema_version": 1,
        "record_type": "native source browser observational comparison; NOT full-game M3",
        "games": games,
        "game_count": len(games),
        "policy_count": sum(x["tested_policy_count"] for x in games),
        "competing_goals_not_comparable_across_games": True,
        "human_play_time_verified": False,
        "strict_auto_balance_ready_count": 0,
        "legacy_registry_unchanged": True,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--game", choices=sorted(SOURCES))
    args = parser.parse_args()
    result = build()
    if args.write:
        OUT.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    if args.check:
        require(OUT.is_file(), "frozen native policy portfolio is missing")
        require(json.loads(OUT.read_text(encoding="utf-8")) == result,
                "native browser policy index drifted from original source")
    if args.game:
        result = {**result, "games": [g for g in result["games"] if g["game_id"] == args.game],
                  "selected_game": args.game}
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
