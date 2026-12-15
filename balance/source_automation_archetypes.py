"""Hash-checked source archetypes for conservative design inspiration only."""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KNOBS = {"acquisition", "clock", "phase_ticks", "interval", "speed_upgrade",
         "batch_limit", "spending"}
CLOCKS = {"tick_index_phase", "accumulated_calc_dt_one_trigger",
          "once_per_source_calc_dispatch", "recorded_real_time_played_ms",
          "source_loop_not_established_in_this_record",
          "interval_callback_nominal_500ms_wall_delta", "unreviewed"}


def load_automation_archetypes(root=ROOT):
    root = Path(root)
    catalog = json.loads((root/"comparisons/automation-archetypes.json").read_text(encoding="utf-8"))
    evidence = json.loads((root/"sources/deployment-evidence.json").read_text(encoding="utf-8"))
    games = {x["id"]: x for x in json.loads((root/"sources/games.json").read_text(encoding="utf-8"))}
    ad = json.loads((root/"games/ad/inventory.json").read_text(encoding="utf-8"))
    if set(catalog) != {"schema", "scope", "patterns"} or catalog["schema"] != "automation-archetype-evidence-v1":
        raise ValueError("Unknown archetype schema")
    entries, seen = [], set()
    for row in catalog["patterns"]:
        if set(row) != {"game_id", "system", "source", "sha256", "clock", "acquisition",
                        "trigger", "retention", "synthetic_design_knobs",
                        "blocking_gaps", "original_parity_supported"}:
            raise ValueError("Unexpected archetype fields")
        ident = row["game_id"]
        if ident not in games or ident in seen:
            raise ValueError("Missing or duplicate game archetype")
        seen.add(ident)
        if (row["clock"] not in CLOCKS or row["original_parity_supported"] is not False
                or not isinstance(row["blocking_gaps"], list) or not row["blocking_gaps"]
                or not isinstance(row["synthetic_design_knobs"], list)
                or len(set(row["synthetic_design_knobs"])) != len(row["synthetic_design_knobs"])
                or set(row["synthetic_design_knobs"]) - KNOBS):
            raise ValueError("Archetype is ungrounded or wrongly certified")
        if ident == "ad":
            matching = [x for x in ad["file_index"] if x["path"] == row["source"]]
            match = len(matching) == 1 and matching[0]["sha256"] == row["sha256"]
        else:
            matching = [x for x in evidence if x["game_id"] == ident
                        and x["repository_path"] == row["source"]]
            match = (len(matching) == 1 and matching[0]["sha256"] == row["sha256"]
                     and matching[0]["comparison_commit"] == games[ident]["comparison_commit"]
                     and matching[0]["status"] == "VERIFIED")
        if not match:
            raise ValueError("Archetype pinned source mismatch: " + ident)
        entries.append({**row, "source_commit": games[ident]["comparison_commit"],
                        "evidence_scope": "pinned_source_rule_excerpt",
                        "source_game_automation_ready": False})
    if seen != {"ce", "shark", "imr", "ad", "dd", "tpt"}:
        raise ValueError("All six target games require an explicit classified entry")
    return {
        "status": "verified_source_pointers_only",
        "patterns": entries, "games_present": sorted(seen),
        "original_game_parity_verified": False,
        "automatic_balance_ready": False,
        "caveat": "Design knobs are only analogies from source examples; "
                  "time, accounting and reset behavior are not interchangeable. "
                  "An unreviewed archetype is not an absent system.",
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    content = json.dumps(load_automation_archetypes(), ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.write_text(content, encoding="utf-8")
    else:
        print(content, end="")


if __name__=="__main__":
    main()
