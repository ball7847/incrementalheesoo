"""Run with python -m balance from the project root."""
import argparse
from decimal import Decimal, DecimalException
import json
from pathlib import Path

from .designer import design_sweep
from .grid import design_grid, apply_candidate
from .policy_portfolio import policy_portfolio
from .policy_frontier import policy_frontier
from .investment_recovery import investment_recovery
from .robust import policy_robust_grid
from .target_windows import target_window_design
from .cycle_pacing import cycle_pacing_audit
from .integrated_design import integrated_design_report
from .source_proposal import source_backed_proposal
from .calibrated_proposal import calibrated_source_proposal
from .native_tpt_design import tpt_original_scoped_design
from .large_impact import large_economy_impact
from .large_optimizer import coordinate_economy_search
from .upgrade_recommend import recommend_unlock_upgrade, materialize_selected_new_upgrade
from .tpt_upgrade_recommend import tpt_original_upgrade_recommend
from .two_upgrade_portfolio import original_tpt_two_upgrade_portfolio
from .ce_original_bridge import ce_original_economy_bridge
from .observations import compare_observations
from .curve_observations import compare_curve
from .experiments import configured_run, fit_deadline, sensitivity, replace_number
from .model import load_config
from .reporting import dependency_graph, plot_growth, summarize


def encode(value):
    if isinstance(value, Decimal):
        return str(value)
    raise TypeError(f"Unsupported report value: {type(value).__name__}")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    sim = commands.add_parser("simulate")
    sim.add_argument("config", type=Path)
    sim.add_argument("--mode", choices=["idle", "manual", "priority"])
    sim.add_argument("--plot", type=Path)
    sim.add_argument("--summary", action="store_true")
    sens = commands.add_parser("sensitivity")
    sens.add_argument("config", type=Path)
    sens.add_argument("target")
    sens.add_argument("factors", nargs="+", metavar="POINTER=FACTOR")
    fit = commands.add_parser("fit")
    fit.add_argument("config", type=Path)
    fit.add_argument("target")
    fit.add_argument("deadline")
    fit.add_argument("parameter")
    fit.add_argument("low")
    fit.add_argument("high")
    fit.add_argument("--iterations", type=int, default=32)
    design = commands.add_parser("design", help="rank bounded parameter candidates by multiple pacing goals")
    design.add_argument("config", type=Path)
    design.add_argument("--goal", action="append", required=True, metavar="MILESTONE=SECONDS")
    design.add_argument("--parameter", required=True, help="absolute JSON Pointer to one numeric parameter")
    design.add_argument("--low", required=True)
    design.add_argument("--high", required=True)
    design.add_argument("--samples", type=int, default=9)
    design.add_argument("--verify-half-step", action="store_true")
    design.add_argument("--best-config", type=Path, help="export complete best sampled economy config")
    design.add_argument("--require-deadlines", action="store_true", help="require best export to meet all deadlines (and half-step if checked)")
    grid = commands.add_parser("design-grid", help="exhaustively sample 2-3 parameters under a hard evaluation budget")
    grid.add_argument("config", type=Path)
    grid.add_argument("--goal", action="append", required=True, metavar="MILESTONE=SECONDS")
    grid.add_argument("--vary", action="append", required=True, metavar="POINTER=LOW:HIGH:COUNT")
    grid.add_argument("--max-candidates", type=int, default=125)
    grid.add_argument("--verify-half-step", action="store_true")
    grid.add_argument("--best-config", type=Path)
    grid.add_argument("--require-deadlines", action="store_true")
    portfolio = commands.add_parser("policy-portfolio", help="compare policy variants and post-reset production recovery")
    portfolio.add_argument("config", type=Path)
    portfolio.add_argument("variants", type=Path, help="JSON with policies, goals and optional recovery scope")
    frontier = commands.add_parser("policy-frontier", help="compare policy goal event time against currency held exactly at goal")
    frontier.add_argument("config", type=Path)
    frontier.add_argument("variants", type=Path)
    frontier.add_argument("--goal", required=True)
    frontier.add_argument("--currency", required=True)
    investment = commands.add_parser("investment-recovery", help="compare liquid cash recovery vs a named baseline policy")
    investment.add_argument("config", type=Path)
    investment.add_argument("variants", type=Path, help="JSON with baseline and investor policy objects")
    investment.add_argument("--action", required=True, help="purchase action ID")
    investment.add_argument("--currency", required=True, help="currency spent by purchase")
    robust = commands.add_parser("design-robust", help="score finite economic designs across multiple policy variants")
    robust.add_argument("config", type=Path)
    robust.add_argument("variants", type=Path, help="JSON containing goals and 2 to 4 policies")
    robust.add_argument("--vary", action="append", required=True, metavar="POINTER=LOW:HIGH:COUNT")
    robust.add_argument("--max-candidates", type=int, default=36)
    robust.add_argument("--max-total-ticks", type=int, default=120000)
    robust.add_argument("--best-config", type=Path)
    windows = commands.add_parser("design-target-windows", help="fit two-sided pacing targets across multiple policies")
    windows.add_argument("config", type=Path)
    windows.add_argument("variants", type=Path, help="JSON containing goals and 2-4 policies")
    windows.add_argument("--vary", action="append", required=True, metavar="POINTER=LOW:HIGH:COUNT")
    windows.add_argument("--relative-tolerance", required=True, help="allowed early/late fraction, e.g. 0.1")
    windows.add_argument("--verify-half-step", action="store_true")
    windows.add_argument("--max-candidates", type=int, default=36)
    windows.add_argument("--max-total-ticks", type=int, default=240000)
    windows.add_argument("--best-config", type=Path, help="export only a candidate passing every target window")
    cycle = commands.add_parser("cycle-pacing", help="measure 3-5 consecutive reset intervals and acceleration diagnostics")
    cycle.add_argument("config", type=Path)
    cycle.add_argument("variants", type=Path, help="JSON with 2-4 policies")
    cycle.add_argument("--prestige", required=True)
    cycle.add_argument("--currency", required=True)
    cycle.add_argument("--count", type=int, choices=[3, 4, 5], default=5)
    cycle.add_argument("--fast-ratio", default="0.67")
    cycle.add_argument("--slow-ratio", default="1.5")
    integrated = commands.add_parser("design-report", help="search target-time candidates and audit 3-5 prestige cycles")
    integrated.add_argument("config", type=Path)
    integrated.add_argument("specification", type=Path, help="JSON with goals, policies, variations, tolerance and cycle_audit")
    integrated.add_argument("--verify-half-step", action="store_true")
    integrated.add_argument("--max-candidates", type=int, default=36)
    integrated.add_argument("--max-total-ticks", type=int, default=240000)
    integrated.add_argument("--best-config", type=Path, help="write only a qualified economy")
    sourced = commands.add_parser("propose-from-source", help="source-pinned, minimum-change balance parameter proposals")
    sourced.add_argument("config", type=Path)
    sourced.add_argument("specification", type=Path)
    sourced.add_argument("manifest", type=Path, help="SHA-256 pinned source-to-model literals")
    sourced.add_argument("--source-root", type=Path, default=Path("."))
    sourced.add_argument("--verify-half-step", action="store_true")
    sourced.add_argument("--max-candidates", type=int, default=36)
    sourced.add_argument("--max-total-ticks", type=int, default=240000)
    sourced.add_argument("--best-config", type=Path, help="export a qualified candidate economy only")
    calibrated = commands.add_parser("propose-calibrated", help="gate source balance proposals on observed baseline currency and rate curves")
    calibrated.add_argument("config", type=Path)
    calibrated.add_argument("specification", type=Path)
    calibrated.add_argument("manifest", type=Path)
    calibrated.add_argument("observations", type=Path, help="numeric runtime checkpoints and declared scenario")
    calibrated.add_argument("--source-root", type=Path, default=Path("."))
    calibrated.add_argument("--evidence-root", type=Path, help="required to byte-verify externally declared observations")
    calibrated.add_argument("--verify-half-step", action="store_true")
    calibrated.add_argument("--max-candidates", type=int, default=36)
    calibrated.add_argument("--max-total-ticks", type=int, default=240000)
    calibrated.add_argument("--best-config", type=Path, help="export only after matching baseline and qualified goals")
    native_tpt = commands.add_parser("design-native-tpt", help="TPT pinned original UI baseline gate then policy-specific hypothetical economy design")
    native_tpt.add_argument("specification", type=Path)
    native_tpt.add_argument("--evidence-root", type=Path, default=Path("."), help="repo root with frozen original UI observation bytes")
    native_tpt.add_argument("--verify-half-step", action="store_true")
    native_tpt.add_argument("--max-candidates", type=int, default=36)
    native_tpt.add_argument("--max-total-ticks", type=int, default=240000)
    impact = commands.add_parser("impact-audit", help="compare a large interconnected economy across 2-4 policies and multiple numeric changesets")
    impact.add_argument("config", type=Path)
    impact.add_argument("specification", type=Path)
    impact.add_argument("--max-actions", type=int, default=250)
    impact.add_argument("--max-total-ticks", type=int, default=240000)
    large_opt = commands.add_parser("optimize-large", help="bounded coordinate search over 2-30 economic variables in the full model")
    large_opt.add_argument("config", type=Path)
    large_opt.add_argument("specification", type=Path)
    large_opt.add_argument("--max-actions", type=int, default=250)
    large_opt.add_argument("--max-total-ticks", type=int, default=240000)
    new_upgrade = commands.add_parser("recommend-new-upgrade", help="search new state-unlock, upgrade price and effect over existing full economy")
    new_upgrade.add_argument("config", type=Path)
    new_upgrade.add_argument("specification", type=Path)
    new_upgrade.add_argument("--max-candidates", type=int, default=80)
    new_upgrade.add_argument("--max-total-ticks", type=int, default=240000)
    new_upgrade.add_argument("--best-config", type=Path, help="export only a qualified hypothetical economy")
    tpt_upgrade = commands.add_parser("recommend-native-tpt-upgrade", help="original TPT 3-policy UI gate then hypothetical new upgrade design")
    tpt_upgrade.add_argument("specification", type=Path)
    tpt_upgrade.add_argument("--evidence-root", type=Path, default=Path("."))
    tpt_upgrade.add_argument("--max-candidates", type=int, default=80)
    tpt_upgrade.add_argument("--max-total-ticks", type=int, default=240000)
    tpt_upgrade.add_argument("--best-config", type=Path, help="qualified TPT-like model only, not original game source")
    pair = commands.add_parser("recommend-native-tpt-two-upgrades", help="source-gated original TPT baseline then jointly evaluate two hypothetical upgrades")
    pair.add_argument("specification", type=Path)
    pair.add_argument("--evidence-root", type=Path, default=Path("."))
    pair.add_argument("--max-single-candidates", type=int, default=8)
    pair.add_argument("--max-pair-candidates", type=int, default=28)
    pair.add_argument("--max-total-ticks", type=int, default=240000)
    ce_bridge = commands.add_parser("audit-native-ce", help="original CE 187-record source mapping and 5-policy money-interval generic replay, never whole-game parity")
    ce_bridge.add_argument("--records", type=Path, help="pinned CE records.json override for validation")
    ce_bridge.add_argument("--observations", type=Path, help="pinned CE 5-policy source-VM observations override")
    compare = commands.add_parser("compare-observations", help="compare declared original/synthetic event times without auto-attesting provenance")
    compare.add_argument("config", type=Path)
    compare.add_argument("observations", type=Path, help="JSON declared scenario and observed/right-censored goal times")
    compare.add_argument("--verify-evidence-root", type=Path, help="verify declared evidence SHA-256 against bytes within this directory")
    curve = commands.add_parser("compare-curve", help="compare declared source numeric checkpoints with policy model")
    curve.add_argument("config", type=Path)
    curve.add_argument("observations", type=Path)
    curve.add_argument("--verify-evidence-root", type=Path)
    curve.add_argument("--require-within-tolerance", action="store_true", help="fail rather than only report mismatched numeric samples")
    graph = commands.add_parser("graph")
    graph.add_argument("config", type=Path)
    for command in commands.choices.values():
        command.add_argument("--output", type=Path)
    args = parser.parse_args(argv)

    try:
        config = load_config(args.config) if args.command not in {"design-native-tpt", "recommend-native-tpt-upgrade", "recommend-native-tpt-two-upgrades", "audit-native-ce"} else None
        if args.command == "simulate":
            result = configured_run(config, args.mode, record_samples=not args.summary or bool(args.plot))
            if args.plot:
                plot_growth(result, args.plot)
            payload = summarize(result) if args.summary else result
        elif args.command == "sensitivity":
            entries = [pair.split("=", 1) for pair in args.factors]
            factors = dict(entries)
            if len(entries) != len(factors):
                raise ValueError("Duplicate sensitivity parameter")
            payload = sensitivity(config, args.target, factors)
        elif args.command == "fit":
            payload = fit_deadline(config, args.target, args.deadline, args.parameter,
                                   args.low, args.high, iterations=args.iterations)
        elif args.command == "design":
            entries = [pair.split("=", 1) for pair in args.goal]
            if any(len(pair) != 2 or not pair[0] or not pair[1] for pair in entries):
                raise ValueError("Expected each goal as MILESTONE=SECONDS")
            goals = dict(entries)
            if len(entries) != len(goals):
                raise ValueError("Duplicate design goal")
            payload = design_sweep(config, goals, args.parameter, args.low, args.high,
                                   samples=args.samples, verify_half_step=args.verify_half_step)
            if args.best_config:
                selected = payload["best_sample"]
                if not selected["complete"]:
                    raise ValueError("Cannot export a candidate with missing milestones")
                if args.require_deadlines and (not selected["meets_all_deadlines"] or
                         (args.verify_half_step and not selected["half_step_meets_all_deadlines"])):
                    raise ValueError("Best sampled candidate does not meet every required deadline")
                candidate_config = replace_number(config, args.parameter, value=selected["value"])
                args.best_config.write_text(json.dumps(candidate_config, default=encode,
                                                       ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        elif args.command == "design-grid":
            goal_pairs = [pair.split("=", 1) for pair in args.goal]
            if any(len(pair) != 2 or not pair[0] or not pair[1] for pair in goal_pairs):
                raise ValueError("Expected each goal as MILESTONE=SECONDS")
            goals = dict(goal_pairs)
            if len(goals) != len(goal_pairs):
                raise ValueError("Duplicate design goal")
            variations = {}
            for raw in args.vary:
                path, sep, detail = raw.partition("=")
                fields = detail.split(":")
                if not sep or not path or len(fields) != 3 or not all(fields):
                    raise ValueError("Expected --vary POINTER=LOW:HIGH:COUNT")
                if path in variations:
                    raise ValueError("Duplicate design parameter")
                variations[path] = (fields[0], fields[1], int(fields[2]))
            payload = design_grid(config, goals, variations, verify_half_step=args.verify_half_step,
                                  max_candidates=args.max_candidates)
            if args.best_config:
                chosen = payload["best_sample"]
                if not chosen["complete"]:
                    raise ValueError("Cannot export a candidate with missing milestones")
                if args.require_deadlines and (not chosen["meets_all_deadlines"] or
                        (args.verify_half_step and not chosen["half_step_meets_all_deadlines"])):
                    raise ValueError("Best sampled candidate does not meet every required deadline")
                exported = apply_candidate(config, chosen["values"])
                args.best_config.write_text(json.dumps(exported, default=encode,
                                             ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        elif args.command == "policy-portfolio":
            definitions = load_config(args.variants)
            if not isinstance(definitions, dict) or set(definitions) - {"policies", "goals", "recovery"}:
                raise ValueError("Portfolio file must define policies, goals and optional recovery")
            payload = policy_portfolio(config, definitions["policies"], definitions["goals"],
                                       definitions.get("recovery"))
        elif args.command == "policy-frontier":
            variants = load_config(args.variants)
            payload = policy_frontier(config, variants, args.goal, args.currency)
        elif args.command == "investment-recovery":
            definitions = load_config(args.variants)
            payload = investment_recovery(config, definitions, args.action, args.currency)
        elif args.command == "design-robust":
            definitions = load_config(args.variants)
            if not isinstance(definitions, dict) or not set(definitions) >= {"policies", "goals"}:
                raise ValueError("Robust variants require policies and goals")
            variations = {}
            for raw in args.vary:
                path, sep, detail = raw.partition("=")
                fields = detail.split(":")
                if not sep or not path or len(fields) != 3 or not all(fields):
                    raise ValueError("Expected --vary POINTER=LOW:HIGH:COUNT")
                if path in variations:
                    raise ValueError("Duplicate robust parameter")
                variations[path] = (fields[0], fields[1], int(fields[2]))
            payload = policy_robust_grid(config, definitions["goals"], variations,
                                         definitions["policies"], max_candidates=args.max_candidates,
                                         max_total_ticks=args.max_total_ticks)
            if args.best_config:
                best = payload["best_sample"]
                if not best["all_policies_meet_deadlines"]:
                    raise ValueError("Cannot export a design that misses any policy deadline")
                exported = apply_candidate(config, best["values"])
                args.best_config.write_text(json.dumps(exported, default=encode,
                                             ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        elif args.command == "design-target-windows":
            definitions = load_config(args.variants)
            if not isinstance(definitions, dict) or set(definitions) != {"policies", "goals"}:
                raise ValueError("Window variants require exactly policies and goals")
            variations = {}
            for raw in args.vary:
                pointer, sep, spec = raw.partition("=")
                fields = spec.split(":")
                if not sep or not pointer or len(fields) != 3 or not all(fields):
                    raise ValueError("Expected --vary POINTER=LOW:HIGH:COUNT")
                if pointer in variations:
                    raise ValueError("Duplicate design parameter")
                variations[pointer] = (fields[0], fields[1], int(fields[2]))
            payload = target_window_design(
                config, definitions["goals"], variations, definitions["policies"],
                tolerance=args.relative_tolerance, max_candidates=args.max_candidates,
                max_total_ticks=args.max_total_ticks, verify_half_step=args.verify_half_step)
            if args.best_config:
                selected = payload["best_qualified_sample"]
                if selected is None:
                    raise ValueError("No candidate meets every policy target window")
                exported = apply_candidate(config, selected["values"])
                args.best_config.write_text(json.dumps(exported, default=encode,
                                  ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        elif args.command == "cycle-pacing":
            definitions = load_config(args.variants)
            payload = cycle_pacing_audit(config, definitions, prestige=args.prestige,
                                         currency=args.currency, count=args.count,
                                         fast_ratio=args.fast_ratio, slow_ratio=args.slow_ratio)
        elif args.command == "design-report":
            spec = load_config(args.specification)
            payload = integrated_design_report(
                config, spec, verify_half_step=args.verify_half_step,
                max_candidates=args.max_candidates, max_total_ticks=args.max_total_ticks)
            if args.best_config:
                selected = payload["selected_economy_parameters"]
                if selected is None:
                    raise ValueError("No qualified design: economy not exported")
                case = apply_candidate(config, selected)
                args.best_config.write_text(json.dumps(case, default=encode,
                                              ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        elif args.command == "propose-from-source":
            specification = load_config(args.specification)
            manifest = load_config(args.manifest)
            payload = source_backed_proposal(
                config, specification, manifest, source_root=args.source_root,
                verify_half_step=args.verify_half_step,
                max_candidates=args.max_candidates, max_total_ticks=args.max_total_ticks)
            if args.best_config:
                proposed = payload["selected_economy_config"]
                if proposed is None:
                    raise ValueError("No source-pinned candidate meets all stated goal windows")
                args.best_config.write_text(json.dumps(proposed, default=encode,
                                              ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        elif args.command == "propose-calibrated":
            specification = load_config(args.specification)
            manifest = load_config(args.manifest)
            observations = load_config(args.observations)
            payload = calibrated_source_proposal(
                config, specification, manifest, observations,
                source_root=args.source_root, evidence_root=args.evidence_root,
                verify_half_step=args.verify_half_step,
                max_candidates=args.max_candidates, max_total_ticks=args.max_total_ticks)
            if args.best_config:
                proposed = payload["selected_economy_config"]
                if proposed is None:
                    raise ValueError("Baseline curve mismatch or no qualified source candidate; refusing export")
                args.best_config.write_text(json.dumps(proposed, default=encode,
                                              ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        elif args.command == "design-native-tpt":
            specification = load_config(args.specification)
            payload = tpt_original_scoped_design(
                specification, evidence_root=args.evidence_root,
                verify_half_step=args.verify_half_step,
                max_candidates=args.max_candidates, max_total_ticks=args.max_total_ticks)
        elif args.command == "impact-audit":
            specification = load_config(args.specification)
            payload = large_economy_impact(
                config, specification, max_actions=args.max_actions,
                max_total_ticks=args.max_total_ticks)
        elif args.command == "optimize-large":
            specification = load_config(args.specification)
            payload = coordinate_economy_search(
                config, specification, max_actions=args.max_actions,
                max_total_ticks=args.max_total_ticks)
        elif args.command == "recommend-new-upgrade":
            specification = load_config(args.specification)
            payload = recommend_unlock_upgrade(
                config, specification, max_candidates=args.max_candidates,
                max_total_ticks=args.max_total_ticks)
            if args.best_config:
                selected = payload["selected_upgrade"]
                if selected is None:
                    raise ValueError("No qualified newly unlocked upgrade to export")
                economy = materialize_selected_new_upgrade(config, selected)
                args.best_config.write_text(json.dumps(economy, default=encode,
                    ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        elif args.command == "recommend-native-tpt-upgrade":
            specification = load_config(args.specification)
            payload = tpt_original_upgrade_recommend(
                specification, evidence_root=args.evidence_root,
                max_candidates=args.max_candidates,
                max_total_ticks=args.max_total_ticks)
            if args.best_config:
                selected = payload["selected_upgrade"]
                if selected is None:
                    raise ValueError("Original TPT gate or new-upgrade target failed: no model exported")
                source_model = load_config(
                    Path(__file__).resolve().parents[1] /
                    "balance/examples/tpt-p11-source-cache-buy-now.json")
                economy = materialize_selected_new_upgrade(source_model, selected)
                args.best_config.write_text(json.dumps(economy, default=encode,
                    ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        elif args.command == "recommend-native-tpt-two-upgrades":
            payload = original_tpt_two_upgrade_portfolio(
                load_config(args.specification), evidence_root=args.evidence_root,
                max_single_candidates=args.max_single_candidates,
                max_pair_candidates=args.max_pair_candidates,
                max_total_ticks=args.max_total_ticks)
        elif args.command == "audit-native-ce":
            overrides = {}
            if args.records:
                overrides["records_path"] = args.records
            if args.observations:
                overrides["observations_path"] = args.observations
            payload = ce_original_economy_bridge(**overrides)
        elif args.command == "compare-observations":
            reference = load_config(args.observations)
            payload = compare_observations(config, reference, evidence_root=args.verify_evidence_root)
        elif args.command == "compare-curve":
            reference = load_config(args.observations)
            payload = compare_curve(config, reference, evidence_root=args.verify_evidence_root)
            if args.require_within_tolerance and not payload["all_compared_fields_within_tolerance"]:
                raise ValueError("Numeric source curve exceeds declared absolute tolerance")
        else:
            payload = dependency_graph(config)
        output = payload if isinstance(payload, str) else json.dumps(payload, default=encode, ensure_ascii=False, indent=2)
        if args.output:
            args.output.write_text(output + "\n", encoding="utf-8")
        else:
            print(output)
    except (OSError, ValueError, TypeError, KeyError, DecimalException, ImportError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
