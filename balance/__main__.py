"""Run with python -m balance from the project root."""
import argparse
from decimal import Decimal, DecimalException
import json
from pathlib import Path

from .experiments import configured_run, fit_deadline, sensitivity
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
    graph = commands.add_parser("graph")
    graph.add_argument("config", type=Path)
    for command in commands.choices.values():
        command.add_argument("--output", type=Path)
    args = parser.parse_args(argv)

    try:
        config = load_config(args.config)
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
