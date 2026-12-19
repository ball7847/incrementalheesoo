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
from v2_replay import compare_traces, compare_regressions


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


def pokemon_modifiers(profile, effects):
    owned = profile["pokemon"]
    m = {"gpIncrease": 0.0, "gpAmplify": 1.0, "radiusIncrease": 0.0,
         "arrivalIntervalMultiplier": 1.0,
         "discount": {k: 1.0 for k in ("tree","leaves","root","stem")},
         "energyIncrease": {}, "energyAmplify": {}}
    for sid, effect in effects.items():
        if owned.get(sid, 0) < 1 or effect["kind"] in ("unlock","pending"):
            continue
        for part in effect.get("components", [effect]):
            kind, target = part["kind"], part.get("target", "")
            if kind == "discount":
                for upgrade in target.split(","):
                    m["discount"][upgrade] *= (1-part["value"])
            elif kind == "increase":
                if target == "gp":
                    m["gpIncrease"] += part["value"]
                elif target == "radius":
                    m["radiusIncrease"] += part["value"]
                else:
                    dct = m["energyIncrease"]
                    dct[target] = dct.get(target, 0) + part["value"]
            elif kind in ("amplify", "count-amplify"):
                factor = (1 + sum(owned.get(k,0) for k in part["ids"])/100
                          if kind == "count-amplify" else part["value"])
                if target == "gp":
                    m["gpAmplify"] *= factor
                else:
                    dct = m["energyAmplify"]
                    dct[target] = dct.get(target, 1) * factor
            elif kind == "arrival-interval":
                m["arrivalIntervalMultiplier"] *= part["value"]
            else:
                raise ValueError("Unknown Pokemon modifier: "+kind)
    return m


def meets(q, profile, radius_km):
    if "anyOf" in q and not any(meets(part,profile,radius_km) for part in q["anyOf"]):
        return False
    owned=profile["pokemon"]
    if any(owned.get(sid,0)!=n for sid,n in q.get("pokemonZero",{}).items()):
        return False
    for field,lev in (("tree","tl"),("leaves","ll"),("root","rl")):
        if field in q and profile[lev] < q[field]:
            return False
    if "radius" in q and radius_km*1000 < q["radius"]:
        return False
    if "lifetimeGP" in q and Decimal(profile["lifetime"]) < Decimal(q["lifetimeGP"]):
        return False
    if "region" in q:
        return False  # No implemented regions in the source v6 profiles.
    if any(owned.get(sid,0) < n for sid,n in q.get("pokemon",{}).items()):
        return False
    if "pokemonAny" in q and not any(
        owned.get(sid,0) >= n for sid,n in q["pokemonAny"].items()
    ):
        return False
    return True


def compare_object(expected, observed, label):
    if set(expected)!=set(observed):
        raise AssertionError(f"{label} keys mismatch: {set(expected)^set(observed)}")
    for k, val in expected.items():
        if isinstance(val, dict):
            compare_object(val,observed[k],f"{label}.{k}")
        else:
            close(observed[k],val,f"{label}.{k}")


def validate_profile(profile, raw):
    balance=raw["balance"]
    mods=pokemon_modifiers(profile, raw["effects"])
    compare_object(mods,profile["modifiers"],"Pokemon modifiers")
    tl,ll,rl,sl=(profile[k] for k in ("tl","ll","rl","sl"))
    base=(0 if tl==0 else tl*(2**tl-tl**1.1)
          * (1+.12*(ll**(1+sl*.05) if ll else 0)))
    close(profile["lifePerSecond"],base*(1+mods["gpIncrease"])*mods["gpAmplify"],
          "Pokemon LP production")
    meters=(0 if tl==0 else profile["meters"]*(1+mods["radiusIncrease"]))
    close(profile["effectiveMeters"],meters,"Pokemon-modified meters")
    close(profile["radiusKm"],meters/1000,"Pokemon-modified radius")
    close(profile["influenceRate"],
          (0 if tl==0 else 8*(tl+1)*(rl+1)/(profile["meters"]+100)
           *(1+mods["radiusIncrease"])), "Pokemon-modified influence rate")
    by_id={x["id"]:x for x in raw["species"]}
    eligible=[sid for sid,species in by_id.items()
              if meets(species["requires"],profile,profile["radiusKm"])]
    if eligible!=profile["eligible"]:
        raise AssertionError("Pokemon eligibility differs: "+repr((eligible,profile["eligible"])))
    rates={}
    for sid,n in profile["pokemon"].items():
        if sid not in by_id:
            raise AssertionError("Unknown Pokemon "+sid)
        for typ in by_id[sid]["types"]:
            rates[typ]=rates.get(typ,0)+n
    for typ,base_rate in rates.items():
        expected=(base_rate*(1+mods["energyIncrease"].get(typ,0))
                  *mods["energyAmplify"].get(typ,1)
                  *mods["energyAmplify"].get("all-energy",1))
        if typ not in profile["energyRates"]:
            raise AssertionError("Missing "+typ+" energy")
        close(profile["energyRates"][typ],expected,typ+" energy rate")
    if set(rates)!=set(profile["energyRates"]):
        raise AssertionError("Extra energy types")
    return 5+len(eligible)+len(rates)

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
    for profile in raw["assertions"]["profiles"]:
        checks += validate_profile(profile, raw)
    checks += compare_traces(raw,close)
    checks += compare_regressions(raw,close)
    if raw["assertions"]["starterLife"] != "0" or raw["assertions"]["firstLifeRate"] != "1":
        raise AssertionError("First LP purchase mismatch")
    if raw["assertions"]["arrivalWeights"] != [1,2,5,6,6,7,9,15]:
        raise AssertionError("Pokemon influx weights changed")
    return {"status": "PASS", "bounded_checks": checks,
            "source": src["commit"],
            "scope": "v2 360s x 3 traces, 600s RL10 milestone, 50ms Pikachu automation, v6 save roundtrip contract; older save migration and high magnitudes NOT verified"}


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python integrations/poketree/validate-v2.py PATH")
    print(json.dumps(validate(sys.argv[1]), ensure_ascii=False))
