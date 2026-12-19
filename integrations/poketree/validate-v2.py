"""Independent bounded numeric checks for the read-only v2 JS source audit.

This is NOT full Python game engine parity. It validates current cost, LP and
influence fixtures, preserving the legacy v1 research model unchanged.
"""
from decimal import Decimal, ROUND_FLOOR, localcontext
import json
import math
import re
import sys
from pathlib import Path


def close(actual, expected, label, rel=2e-8):
    a, b = float(actual), float(expected)
    if not (math.isfinite(a) and math.isfinite(b)
            and math.isclose(a, b, rel_tol=rel, abs_tol=rel)):
        raise AssertionError(f"{label}: JS={a}, independent model={b}")


def floor(x):
    return int(x.to_integral_value(rounding=ROUND_FLOOR))


def price(config, upgrade, level):
    with localcontext() as context:
        context.prec = 80
        n = Decimal(level)
        if upgrade == "tree":
            initial = config["tree"]["initialCosts"]
            return int(initial[level]) if level < len(initial) else floor(
                Decimal(config["tree"]["baseCost"])
                * Decimal(config["tree"]["geometric"]) ** (level - 1))
        if upgrade == "leaves":
            p = config["leaves"]
            return floor(
                (Decimal(p["baseCost"]) + Decimal(p["linearIncrement"]) * n)
                * Decimal(p["scalingMultiplier"]) ** max(0, level - p["scalingStartLevel"]))
        if upgrade == "root":
            p = config["root"]
            return floor(Decimal(p["baseCost"]) * Decimal(p["geometric"]) ** level
                         * Decimal(p["quadratic"]) ** (level * level))
        if upgrade == "stem":
            p = config["stem"]
            return floor(Decimal(p["baseCost"]) * Decimal(p["geometric"]) ** level)
        raise ValueError("Unsupported upgrade")


def validate(file):
    raw = json.loads(Path(file).read_text(encoding="utf-8"))
    if raw.get("schema") != "poketree-snapshot-v2-audit":
        raise ValueError("Unsupported v2 audit schema")
    if raw.get("status") != "research-only-not-python-parity":
        raise ValueError("Audit must not claim full engine parity")
    src = raw["source"]
    if src["repository"] != "ball7847/poketreeincremental":
        raise ValueError("Unexpected source repository")
    if not re.fullmatch(r"[0-9a-f]{40}", src["commit"]):
        raise ValueError("Invalid game commit SHA")
    if len(src["sha256"]) < 6 or any(not re.fullmatch(r"[0-9a-f]{64}", val)
                                      for val in src["sha256"].values()):
        raise ValueError("Source hashes absent")
    if raw.get("saveVersion") != 6:
        raise ValueError("Save version has drifted")
    balance = raw["balance"]
    if balance["unlockTreeLevel"] != {"tree": 0, "leaves": 2, "root": 10, "stem": 20}:
        raise ValueError("Unexpected upgrade unlocks")
    species = raw["species"]
    if len(species) != 41 or len({s["id"] for s in species}) != 41:
        raise ValueError("Unsupported Pokemon roster")
    if set(raw["effects"]) != {s["id"] for s in species}:
        raise ValueError("Effect map and roster diverge")
    checks = 0
    for item in raw["assertions"]["costs"]:
        upgrade, level = item["id"], item["level"]
        expected = price(balance, upgrade, level)
        close(item["life"], expected, f"{upgrade} level {level} LP price")
        target = level + 1
        if upgrade == "stem":
            gate, energy_type = 0, None
        elif upgrade == "leaves":
            gate, energy_type = (target if target >= 11 else 0), "grass"
        else:
            gate = (floor(Decimal(10) * Decimal("1.5") ** (target - 20))
                    if target >= 20 else 0)
            energy_type = "normal" if upgrade == "tree" else "ground"
        close(item["energy"], gate, f"{upgrade} level {level} energy")
        if item["type"] != energy_type:
            raise AssertionError(f"{upgrade} energy type drift")
        checks += 3
    for item in raw["assertions"]["productions"]:
        tl, ll, sl = (item[k] for k in ("tl", "ll", "sl"))
        expected = (0 if tl == 0 else
                    tl * (2 ** tl - tl ** 1.1) * (1 + .12 * (
                        ll ** (1 + sl * .05) if ll else 0)))
        close(item["lifePerSecond"], expected, f"TL{tl} LL{ll} SL{sl} production")
        checks += 1
    for item in raw["assertions"]["influences"]:
        tl, rl, meters, seconds = (item[k] for k in ("tl", "rl", "meters", "seconds"))
        factor = 0 if tl == 0 else 8 * (tl + 1) * (rl + 1)
        expected = max(meters, math.sqrt((meters+100)**2 + 2*factor*seconds)-100)
        close(item["after"], expected, f"TL{tl} RL{rl} influence")
        checks += 1
    if raw["assertions"]["starterLife"] != "0" or raw["assertions"]["firstLifeRate"] != "1":
        raise AssertionError("First LP purchase mismatch")
    if raw["assertions"]["arrivalWeights"] != [1,2,5,6,6,7,9,15]:
        raise AssertionError("Pokemon influx weights changed")
    return {"status": "PASS", "bounded_checks": checks,
            "source": src["commit"],
            "scope": "v2 numeric cost/LP/influence fixtures only; full tick/arrival/effects parity NOT verified"}


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python -m integrations.poketree.validate-v2 PATH")
    print(json.dumps(validate(sys.argv[1]), ensure_ascii=False))
