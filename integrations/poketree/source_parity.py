"""Compare Python model with pinned actual PokeTree JavaScript engine fixtures."""
from decimal import Decimal
import json
import math
import sys
from .model import Model, State, d


def close(a,b,label):
    aa,bb=float(a),float(b)
    if not math.isclose(aa,bb,rel_tol=2e-9,abs_tol=2e-9):
        raise AssertionError(f"{label}: game JS={a}; research Python={b}")


def check(path):
    data=json.loads(open(path,encoding="utf-8").read())
    model=Model();conf=model.config;b=data["balance"]
    # Fail closed when source snapshot and actual game disagree on any rules.
    if data["species"]!=conf["species"]:
        raise AssertionError("Source Pokemon data drifted from pinned snapshot")
    for u in ("tree","leaves","root"):
        c=conf["costs"][u];v=b[u]
        for name,p in (("base","baseCost"),("geometric","geometric"),("quadratic","quadratic")):
            if Decimal(c[name])!=Decimal(v[p]):raise AssertionError(f"Source {u}.{name} drift")
    if Decimal(conf["base_growth_per_second"])!=Decimal(b["baseGrowthPerSecond"]):
        raise AssertionError("Base GP production drift")
    if Decimal(conf["tree_production_power"])!=Decimal(str(b["tree"]["productionPower"])):
        raise AssertionError("Tree production power drift")
    if Decimal(conf["leaves_additive_bonus"])!=Decimal(b["leaves"]["additiveBonusPerLevel"]):
        raise AssertionError("LL additive bonus drift")
    for a,n in (("base","basePower"),("tree","treePower"),("root","rootPower"),("synergy","synergy")):
        close(b["influence"][n],conf["influence"][a],a)
    gate=conf["energy_gate"];g=b["energyGate"]
    if gate["first_target_level"]!=g["startTargetLevel"] or gate["types"]!=g["types"]:
        raise AssertionError("Level20 energy gate drift")
    if Decimal(gate["base_cost"])!=Decimal(g["baseCost"]) or Decimal(gate["geometric"])!=Decimal(g["geometric"]):
        raise AssertionError("Energy gate cost drift")
    checks=0
    for idx,x in enumerate(data["values"]):
        s=State(levels=x["levels"],pokemon=x["pokemon"],lifetime=d(x["lifetime"]))
        close(x["radius"],model.radius(s),f"radius fixture {idx}")
        close(x["interval"],model.interval(model.radius(s)),f"arrival fixture {idx}")
        close(x["gpRate"],model.growth_rate(s),f"GP fixture {idx}")
        if x["eligible"]!=[v["id"] for v in model.eligible(s)]:
            raise AssertionError(f"Species eligibility mismatch fixture {idx}")
        checks+=4
    for u,records in data["costs"].items():
        for entry in records:
            gp,typ,energy=model.upgrade_costs(u,entry["level"])
            close(entry["gp"],gp,f"{u}{entry['level']} GP")
            close(entry["energy"],energy,f"{u}{entry['level']} energy")
            if entry["energyType"]!=typ:raise AssertionError("Energy type drift")
            checks+=3
    if data["weights"]!=[model.weight(n) for n in (0,1,2,3,4,6,18,102)]:
        raise AssertionError("Pokemon draw weight drift")
    if data["firstArrival"]["pokemon"]!={"rattata":1}:
        raise AssertionError("First arrival transition unexpected")
    if data["rootFirstPurchase"]!={"bought":True,"root":1}:
        raise AssertionError("First root purchase unexpected")
    return {"checks":checks+3,"result":"PASS","source_sha":conf["source"]["commit"],
            "scope":"formula/eligibility/cost/individual first transitions; not full-game numerical identity"}


def main():
    if len(sys.argv)!=2:raise SystemExit("usage: python -m integrations.poketree.source_parity JSON_FROM_ACTUAL_JS")
    print(json.dumps(check(sys.argv[1]),ensure_ascii=False))


if __name__=="__main__":main()
