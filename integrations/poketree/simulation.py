"""PokeTree fixed-step research simulator; intentionally never imported by the game.

Frame contract: game's tick accrues GP and existing Pokemon energy BEFORE
drawing Pokemon arrivals. Synthetic policy then buys at the tick boundary.
Actions are modelled as hypothetical automatic/manual checks, NOT installed
in the original game. Offline, region buffs, prestige are unsupported.
"""
from dataclasses import dataclass
from decimal import Decimal, localcontext
import math
import random
from .model import Model, State, TYPES, d

POLICIES=("idle","tree-first","leaves-first","root-first","balanced","gate-aware")


@dataclass(frozen=True)
class Options:
    horizon: int = 1800
    step: float = 1.0
    seed: int = 0
    policy: str = "balanced"
    purchase_every: float = 1.0
    event_limit: int = 5000
    sample_every: int = 60
    fixed_draw: float | None = None  # deterministic only for JS parity experiments


def validate(options):
    if options.policy not in POLICIES:raise ValueError("Unknown policy")
    if not isinstance(options.horizon,int) or not 0<options.horizon<=86400:raise ValueError("Horizon must be in 1..86400 seconds")
    if not math.isfinite(options.step) or not 0<options.step<=1:raise ValueError("Game tick must be in (0,1]")
    if not math.isfinite(options.purchase_every) or options.purchase_every<options.step:raise ValueError("Purchase interval must be >= step")
    if not isinstance(options.seed,int):raise ValueError("Seed must be integer")
    if not isinstance(options.event_limit,int) or options.event_limit<0:raise ValueError("Invalid event budget")
    if not isinstance(options.sample_every,int) or options.sample_every<1:raise ValueError("Invalid sample period")
    if options.fixed_draw is not None and (not math.isfinite(options.fixed_draw) or not 0<=options.fixed_draw<1):raise ValueError("Invalid fixed random draw")
    if math.ceil(options.horizon/options.step)>200000:raise ValueError("Too many ticks")


def ordered_upgrades(policy,state,model):
    if policy=="idle":return []
    if policy=="tree-first":return ["tree","leaves","root"]
    if policy=="leaves-first":return ["leaves","tree","root"]
    if policy=="root-first":return ["root","tree","leaves"]
    if policy=="gate-aware":
        # Explicit demonstration heuristic: first enable ground and grass sources.
        if state.levels["root"]<10:return ["root","tree","leaves"]
        if state.levels["tree"]<16:return ["tree","root","leaves"]
    ids=["tree","leaves","root"]
    return sorted(ids,key=lambda u:(state.levels[u],ids.index(u)))


def simulate(model=None,options=Options()):
    validate(options)
    m=model or Model()
    s=State()
    rng=random.Random(options.seed)
    if options.fixed_draw is not None:
        class FixedRng:
            def random(self):return options.fixed_draw
        rng=FixedRng()
    first_unlock={}
    first_capture={}
    first_gate_purchase={}
    first_level={}
    events=[]
    snapshots=[]
    observed=set()
    truncated=0
    arrivals=0
    purchases=0
    paid_gp={u:Decimal(0) for u in s.levels}
    paid_energy={u:Decimal(0) for u in s.levels}
    wait_seconds=0.0
    next_purchase=options.purchase_every
    next_sample=options.sample_every

    def record(entry):
        nonlocal truncated
        if len(events)<options.event_limit:events.append(entry)
        else:truncated+=1

    def check_unlock(now):
        for spec in m.eligible(s):
            sid=spec["id"]
            if sid not in first_unlock:
                first_unlock[sid]=round(now,8)
                record({"t":round(now,8),"event":"unlock","species":sid})

    with localcontext() as ctx:
        ctx.prec=60
        check_unlock(0)
        ticks=math.ceil(options.horizon/options.step)
        for step_no in range(ticks):
            start=step_no*options.step
            now=min(options.horizon,start+options.step)
            dt=now-start
            if dt<=0:break
            gain=m.growth_rate(s)*d(dt)
            s.gp+=gain;s.lifetime+=gain
            rates=m.energy_rates(s)
            for t in TYPES:
                if rates[t]:s.energy[t]+=d(rates[t])*d(dt)
            # Consistent with game's same-tick lifetimeGP eligibility.
            candidates=m.eligible(s)
            if not candidates:
                wait_seconds+=dt
            else:
                s.arrival_elapsed+=dt
                period=m.interval(m.radius(s))
                arrivals_this_tick=0
                while s.arrival_elapsed+1e-10>=period:
                    if arrivals_this_tick>=100000:raise RuntimeError("Arrival budget exceeded")
                    s.arrival_elapsed-=period
                    candidates=m.eligible(s)
                    sid=m.draw(candidates,s.pokemon,rng)
                    s.pokemon[sid]=s.pokemon.get(sid,0)+1
                    arrivals+=1;arrivals_this_tick+=1
                    if sid not in first_capture:
                        first_capture[sid]=round(now,8)
                        record({"t":round(now,8),"event":"first_capture","species":sid})
                    # Recalculate candidates on next arrival, as in the game.
            check_unlock(now)
            if options.policy!="idle" and now+1e-9>=next_purchase:
                choice=next((u for u in ordered_upgrades(options.policy,s,m) if m.can_buy(s,u)),None)
                if choice is not None:
                    old_level=s.levels[choice]
                    price,etype,ecost=m.upgrade_costs(choice,old_level)
                    assert m.buy(s,choice)
                    purchases+=1
                    paid_gp[choice]+=price
                    paid_energy[choice]+=ecost
                    target=s.levels[choice]
                    if target==20 and choice not in first_gate_purchase:first_gate_purchase[choice]=round(now,8)
                    if target in (8,10,16,19,20,21) and (choice,target) not in observed:
                        observed.add((choice,target))
                        first_level[f"{choice}:{target}"]=round(now,8)
                        record({"t":round(now,8),"event":"purchase","upgrade":choice,"level":target})
                next_purchase+=options.purchase_every
                while next_purchase<=now+1e-9:next_purchase+=options.purchase_every
            check_unlock(now)
            if now+1e-9>=next_sample or step_no==ticks-1:
                snapshots.append({"t":round(now,8),"levels":s.levels.copy(),"gp":str(s.gp),"growth_per_second":str(m.growth_rate(s)),
                                  "lifetime_gp":str(s.lifetime),"radius_km":m.radius(s),
                                  "population":sum(s.pokemon.values()),"energy":{t:str(s.energy[t]) for t in ("normal","grass","ground")},
                                  "available_species":len(m.eligible(s))})
                while next_sample<=now+1e-9:next_sample+=options.sample_every

    return {"metadata":{"engine":"poketree-research-fixed-step-v1","source":m.config["source"],"policy":options.policy,
                        "game_seconds":options.horizon,"step_seconds":options.step,"purchase_every_seconds":options.purchase_every,
                        "seed":options.seed,"timing":"game time only; synthetic action policy; no offline","precision":"Python decimal early-game approximation; break_eternity not bit-equivalent"},
            "final":{"levels":s.levels.copy(),"gp":str(s.gp),"lifetime_gp":str(s.lifetime),"growth_per_second":str(m.growth_rate(s)),
                     "radius_km":m.radius(s),"pokemon":dict(s.pokemon),
                     "energy":{t:str(v) for t,v in s.energy.items()},
                     "energy_rates":m.energy_rates(s),"arrival_elapsed_seconds":s.arrival_elapsed},
            "milestones":{"first_unlock":first_unlock,"first_capture":first_capture,"first_gate_purchase":first_gate_purchase,"first_level":first_level},
            "accounting":{"arrivals":arrivals,"purchases":purchases,"no_species_seconds":round(wait_seconds,8),
                          "spent_gp":{u:str(v) for u,v in paid_gp.items()},
                          "spent_energy":{u:str(v) for u,v in paid_energy.items()}},
            "samples":snapshots,"events":events,"truncated_events":truncated,
            "limitations":["Not actual manual player behavior","No region buffs, offline progression, automation or prestige",
                           "Fixed-step approximates UI frame timing","PokeTree source snapshot is pinned; changes require resync",
                           "No proof of globally optimal buying policy"]}


def experiment(model=None,policies=("idle","balanced","gate-aware"),seeds=(0,1,2,3),horizon=1800,step=1):
    m=model or Model()
    if not seeds or not policies:raise ValueError("Need policies and seeds")
    if len(policies)*len(seeds)>60:raise ValueError("Run budget exceeded (60)")
    cases=[]
    for p in policies:
        for seed in seeds:
            r=simulate(m,Options(horizon=horizon,step=step,seed=seed,policy=p,event_limit=0))
            cases.append({"policy":p,"seed":seed,"levels":r["final"]["levels"],
                          "radius_km":r["final"]["radius_km"],"population":sum(r["final"]["pokemon"].values()),
                          "first_capture":r["milestones"]["first_capture"],
                          "first_gate_purchase":r["milestones"]["first_gate_purchase"],
                          "no_species_seconds":r["accounting"]["no_species_seconds"]})
    summaries={}
    for p in policies:
        rs=[r for r in cases if r["policy"]==p]
        summaries[p]={"trials":len(rs),"population_min":min(r["population"] for r in rs),
                      "population_max":max(r["population"] for r in rs),
                      "population_mean":sum(r["population"] for r in rs)/len(rs),
                      "first_captures_observed":{sid:sum(sid in r["first_capture"] for r in rs) for sid in m.by_id},
                      "first_gate_purchases_observed":{u:sum(u in r["first_gate_purchase"] for r in rs) for u in ("tree","leaves","root")}}
    return {"source":m.config["source"],"cases":cases,"summary":summaries,
            "limitations":["Only evaluated declared policies/seeds; not optimal",
                           "Noncaptures are right-censored, not assigned invented capture times",
                           "Fixed-step, game-time-only probabilistic synthetic experiment"]}
