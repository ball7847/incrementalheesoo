"""Export only a qualified design with observed usage of ALL new structural objects.

Independent named gate; the ordinary export API remains unchanged.
"""
import argparse
from decimal import Decimal
import json
from pathlib import Path

from .structural_content_coverage import audit_added_content_coverage
from .structural_design_package import export_structural_design
from .structural_scenario_cli import _json_safe


def export_content_covered_design(spec):
    if not isinstance(spec, dict) or set(spec) != {"portfolio"}:
        raise ValueError("Expected one declared structural portfolio")
    coverage = audit_added_content_coverage(spec)
    selected = coverage["coverage_recommended_id"]
    if selected is None:
        return {
            "status": "no_qualified_new_content_export",
            "selected_id": None,
            "package": None,
            "coverage_audit": coverage,
            "source_game_parity_verified": False,
            "user_approved": False,
            "automatically_applied": False,
            "caveat": "No candidate passed both goal timing and observed execution "
                      "of each new structural object under declared policies.",
        }
    exported = export_structural_design({
        "portfolio": spec["portfolio"], "selected_id": selected})
    if exported["package"] is None or exported["selected_id"] != selected:
        raise ValueError("Coverage selection disagrees with qualified design export")
    return {
        "status": "qualified_observed_new_content_design_package",
        "selected_id": selected,
        "package": exported["package"],
        "coverage_audit": coverage,
        "source_game_parity_verified": False,
        "user_approved": False,
        "automatically_applied": False,
        "caveat": (
            "Only finite synthetic candidate policies. A generated automation "
            "actually acting is stricter than mere unlock; simulated observed "
            "usage is still not independent evidence of usefulness, cost "
            "efficiency, original-game source parity, or user approval. "
            "Existing-object edits and new economy action/currency content "
            "remain outside the coverage check."
        ),
    }


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("specification", type=Path)
    p.add_argument("--output", type=Path)
    args = p.parse_args(argv)
    data = json.loads(args.specification.read_text(encoding="utf-8"),
                      parse_float=Decimal)
    out = json.dumps(export_content_covered_design(data), default=_json_safe,
                     ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.write_text(out, encoding="utf-8")
    else:
        print(out, end="")


if __name__ == "__main__":
    main()
