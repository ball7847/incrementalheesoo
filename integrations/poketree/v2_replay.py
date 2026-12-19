"""Bounded independent replay of actual PokeTree v6 tick/purchase traces.

This does NOT replace legacy simulator, and is not certified at huge magnitudes.
No external API, no game state writes; consumes the source-extracted v2 snapshot.
"""
from __future__ import annotations
from dataclasses import dataclass, field
from decimal import Decimal, ROUND_FLOOR, localcontext
import math

UPGRADES = ("tree", "leaves", "root", "stem")
TYPES = ("normal", "fire", "water", "electric", "grass", "ice", "fighting",
         "poison", "ground", "flying", "psychic", "bug", "rock", "ghost",
         "dragon", "dark", "steel", "fairy")


@dataclass
class State:
    life: float = 10.0
    lifetime: float = 0.0
    levels: dict = field(default_factory=lambda: dict.fromkeys(UPGRADES, 0))
    pokemon: dict = field(default_factory=dict)
    energy: dict = field(default_factory=lambda: dict.fromkeys(TYPES, 0.0))
    arrival_elapsed: float = 0.0
    influence_meters: float = 0.0
    influence_power: float = 8.0
    milestone: dict | None = None
    seconds: float = 0.0
    auto_buy: dict = field(default_factory=lambda: dict.fromkeys(UPGRADES, False))


def floor_decimal(value):
    return int(value.to_integral_value(rounding=ROUND_FLOOR))


class Replay:
    def __init__(self, snapshot):
        self.data = snapshot
        self.balance = snapshot["balance"]
        self.species = snapshot["species"]
        self.species_by_id = {x["id"]: x for x in self.species}
        self.effects = snapshot["effects"]

    def cost(self, upgrade, level, state=None):
        b = self.balance
        with localcontext() as context:
            context.prec = 80
            n = Decimal(level)
            if upgrade == "tree":
                p = b["tree"]
                x = (Decimal(p["initialCosts"][level]) if level < 2
                     else Decimal(p["baseCost"])*Decimal(p["geometric"])**(level-1))
            elif upgrade == "leaves":
                p = b["leaves"]
                x = ((Decimal(p["baseCost"])+Decimal(p["linearIncrement"])*n)
                     * Decimal(p["scalingMultiplier"]) ** max(0,level-p["scalingStartLevel"]))
            elif upgrade == "root":
                p = b["root"]
                x = (Decimal(p["baseCost"])*Decimal(p["geometric"])**level
                     * Decimal(p["quadratic"])**(level*level))
            elif upgrade == "stem":
                p = b["stem"]
                x = Decimal(p["baseCost"])*Decimal(p["geometric"])**level
            else:
                raise ValueError("Unexpected upgrade: "+upgrade)
            base = floor_decimal(x)
        discount = self.modifiers(state)["discount"][upgrade] if state else 1
        return float(math.floor(base*discount))

    def energy_cost(self, upgrade, level):
        target = level+1
        if upgrade == "stem":
            return None, 0
        if upgrade == "leaves":
            return "grass", target if target>=11 else 0
        return ("normal" if upgrade=="tree" else "ground"), (
            math.floor(10*1.5**(target-20)) if target>=20 else 0)

    def modifiers(self, state):
        m = {"gpIncrease":0.0,"gpAmplify":1.0,"radiusIncrease":0.0,
             "arrivalIntervalMultiplier":1.0,
             "discount":{u:1.0 for u in UPGRADES},
             "energyIncrease":{},"energyAmplify":{}}
        if state is None:
            return m
        for sid,e in self.effects.items():
            if state.pokemon.get(sid,0)<1 or e["kind"] in ("unlock","pending"):
                continue
            for x in e.get("components",[e]):
                kind,target=x["kind"],x.get("target","")
                if kind=="discount":
                    for u in target.split(","):
                        m["discount"][u]*=1-x["value"]
                elif kind=="increase":
                    if target=="gp":
                        m["gpIncrease"]+=x["value"]
                    elif target=="radius":
                        m["radiusIncrease"]+=x["value"]
                    else:
                        dic=m["energyIncrease"]
                        dic[target]=dic.get(target,0)+x["value"]
                elif kind in ("amplify","count-amplify"):
                    factor=(1+sum(state.pokemon.get(k,0) for k in x["ids"])/100
                            if kind=="count-amplify" else x["value"])
                    if target=="gp":
                        m["gpAmplify"]*=factor
                    else:
                        dic=m["energyAmplify"]
                        dic[target]=dic.get(target,1)*factor
                elif kind=="arrival-interval":
                    m["arrivalIntervalMultiplier"]*=x["value"]
                else:
                    raise ValueError("Unexpected modifier kind: "+kind)
        return m

    def production(self,s):
        tl,ll,sl=(s.levels[k] for k in ("tree","leaves","stem"))
        if tl==0:return 0.0
        mod=self.modifiers(s)
        effective_leaves=ll**(1+sl*.05) if ll else 0
        return (tl*(2**tl-tl**1.1)*(1+.12*effective_leaves)
                *(1+mod["gpIncrease"])*mod["gpAmplify"])

    def energy_rates(self,s):
        rates={}
        for sid,n in s.pokemon.items():
            for typ in self.species_by_id[sid]["types"]:
                rates[typ]=rates.get(typ,0)+n
        mod=self.modifiers(s)
        return {typ:rate*(1+mod["energyIncrease"].get(typ,0))
                *mod["energyAmplify"].get(typ,1)
                *mod["energyAmplify"].get("all-energy",1)
                for typ,rate in rates.items()}

    def influence_km(self,s):
        return (0 if s.levels["tree"]==0 else
                s.influence_meters*(1+self.modifiers(s)["radiusIncrease"])/1000)

    def eligible(self,s,radius):
        def meets(q):
            if "anyOf" in q and not any(meets(x) for x in q["anyOf"]):
                return False
            if any(s.pokemon.get(id,0)!=n for id,n in q.get("pokemonZero",{}).items()):
                return False
            if any(s.levels[k]<q[k] for k in ("tree","leaves","root") if k in q):
                return False
            if "radius" in q and radius*1000<q["radius"]:
                return False
            if "lifetimeGP" in q and s.lifetime<float(q["lifetimeGP"]):
                return False
            if "region" in q:
                return False
            if any(s.pokemon.get(id,0)<n for id,n in q.get("pokemon",{}).items()):
                return False
            if "pokemonAny" in q and not any(
                s.pokemon.get(id,0)>=n for id,n in q["pokemonAny"].items()
            ):
                return False
            return True
        return [x for x in self.species if meets(x["requires"])]

    @staticmethod
    def weight(n):
        return 1 if n==0 else 2 if n==1 else 5 if n==2 else 5+math.isqrt(n-2)

    def arrival_interval(self,radius,modifier=1):
        return max(1,60*math.exp(-math.log(60)*radius/10))*modifier

    def arrival(self,s,seconds,draw=0.25):
        radius=self.influence_km(s)
        if not self.eligible(s,radius):
            return
        s.arrival_elapsed+=seconds
        loops=0
        while True:
            period=self.arrival_interval(radius,self.modifiers(s)["arrivalIntervalMultiplier"])
            if s.arrival_elapsed+1e-10<period:
                break
            loops+=1
            if loops>100000:
                raise ValueError("Pokemon arrival budget exceeded")
            s.arrival_elapsed-=period
            candidates=self.eligible(s,radius)
            if not candidates:break
            total=sum(self.weight(s.pokemon.get(x["id"],0)) for x in candidates)
            pick=draw*total
            selected=candidates[-1]["id"]
            for x in candidates:
                pick-=self.weight(s.pokemon.get(x["id"],0))
                if pick<0:
                    selected=x["id"]
                    break
            s.pokemon[selected]=s.pokemon.get(selected,0)+1
        s.arrival_elapsed=max(0,s.arrival_elapsed)

    def buy(self,s,upgrade):
        level=s.levels[upgrade]
        if level>=self.balance["maxUpgradeLevel"]:
            return False
        if s.levels["tree"]<self.balance["unlockTreeLevel"][upgrade]:
            return False
        price=self.cost(upgrade,level,s)
        typ,energy=self.energy_cost(upgrade,level)
        if s.life<price or (energy>0 and s.energy[typ]<energy):
            return False
        s.life-=price
        if energy>0:
            s.energy[typ]-=energy
        s.levels[upgrade]+=1
        if s.milestone is None and s.levels["tree"]>=10 and s.levels["root"]>=10:
            meters=s.influence_meters
            target=self.balance["influence"]["targetMeters"]
            offset=self.balance["influence"]["dragMeters"]
            power=0 if meters>=target else (
                ((target+offset)**2-(meters+offset)**2)/
                (2*self.balance["influence"]["targetSeconds"]
                 *(s.levels["tree"]+1)*(s.levels["root"]+1)))
            s.influence_power=power or s.influence_power
            s.milestone={"atSeconds":s.seconds,"startMeters":meters,
                         "power":s.influence_power,"tree":s.levels["tree"],
                         "root":s.levels["root"]}
        return True

    def tick(self,s,seconds,draw=.25):
        if not 0<=seconds<=1:
            raise ValueError("Tick outside game-defined range")
        gain=self.production(s)*seconds
        rates=self.energy_rates(s)
        for typ,rate in rates.items():
            s.energy[typ]+=rate*seconds
        s.life+=gain
        s.lifetime+=gain
        if s.levels["tree"]==0:
            s.influence_meters=0
        else:
            p=s.influence_power*(s.levels["tree"]+1)*(s.levels["root"]+1)
            offset=self.balance["influence"]["dragMeters"]
            s.influence_meters=max(s.influence_meters,math.sqrt(
                (s.influence_meters+offset)**2+2*p*seconds)-offset)
        s.seconds+=seconds
        self.arrival(s,seconds,draw)
        if s.pokemon.get("pikachu",0)>0:
            for upgrade in UPGRADES:
                if s.auto_buy[upgrade]:
                    self.buy(s,upgrade)

    def trace(self,policy,horizon=360,draw=.25):
        s=State()
        checkpoints=[]
        for second in range(1,horizon+1):
            self.tick(s,1,draw)
            if policy!="idle":
                order=(UPGRADES if policy=="tree-first" else
                       tuple(sorted(UPGRADES,key=lambda k:(s.levels[k],UPGRADES.index(k)))))
                for upgrade in order:
                    if self.buy(s,upgrade):
                        break
            if second%30==0:
                checkpoints.append({"t":second,"levels":dict(s.levels),
                    "life":s.life,"lifetime":s.lifetime,
                    "radiusKm":self.influence_km(s),
                    "rawMeters":s.influence_meters,"influencePower":s.influence_power,
                    "milestone":dict(s.milestone) if s.milestone else None,
                    "pokemon":dict(s.pokemon),"arrivalElapsed":s.arrival_elapsed,
                    "energy":dict(s.energy)})
        return checkpoints


def compare_regressions(snapshot,close):
    """Replay source v6 milestone calibration and 50ms Pikachu automation.

    The save fixture independently checks the JSON contract; this is not
    a full cross-language save migration implementation.
    """
    model=Replay(snapshot)
    checks=0
    milestone=snapshot["assertions"]["milestoneScenario"]
    st=State(life=1e12,lifetime=1e12,
             levels=dict(milestone["levelsBefore"]),
             influence_meters=milestone["startMeters"],
             seconds=milestone["startSeconds"])
    if not model.buy(st,"root"):
        raise AssertionError("Milestone RL10 purchase refused")
    if st.milestone is None:
        raise AssertionError("Milestone calibration missing")
    for k in ("atSeconds","startMeters","power","tree","root"):
        close(milestone["milestone"][k],st.milestone[k],"Milestone "+k)
        checks+=1
    for _ in range(600):
        model.tick(st,1,.25)
    after=milestone["after600"]
    close(after["rawMeters"],st.influence_meters,"600s milestone raw radius",rel=1e-7)
    close(after["effectiveRadiusKm"],model.influence_km(st),
          "600s milestone effective radius",rel=1e-7)
    close(after["arrivalElapsed"],st.arrival_elapsed,
          "600s milestone arrival clock",rel=1e-6)
    if after["levels"]!=st.levels or after["pokemon"]!=st.pokemon:
        raise AssertionError("600s milestone population or levels diverged")
    checks+=5

    scenario=snapshot["assertions"]["automationScenario"]
    start=scenario["start"]
    auto=State(life=float(start["life"]),lifetime=float(start["lifetime"]),
               levels=dict(start["levels"]),pokemon=dict(start["pokemon"]),
               energy={k:float(v) for k,v in start["energy"].items()},
               influence_meters=float(start["meters"]),
               seconds=45,auto_buy=dict(start["autoBuy"]))
    model.tick(auto,scenario["dt"],.25)
    observed=scenario["after"]
    if auto.levels!=observed["levels"] or auto.pokemon!=observed["pokemon"]:
        raise AssertionError("Pikachu auto-buy levels or species count diverged")
    for key,val in (("life",auto.life),("lifetime",auto.lifetime),("meters",auto.influence_meters)):
        close(observed[key],val,"50ms Pikachu auto-buy "+key,rel=1e-6)
        checks+=1
    for kind,v in auto.energy.items():
        close(observed["energy"][kind],v,"50ms auto-buy energy "+kind,rel=1e-6)
        checks+=1

    save=snapshot["assertions"]["saveScenario"]
    payload=__import__("json").loads(save["serialized"])
    if payload.get("version")!=6 or save["version"]!=6:
        raise AssertionError("Unexpected save version")
    if payload["levels"]!=save["restored"]["levels"] or payload["pokemon"]!=save["restored"]["pokemon"]:
        raise AssertionError("v6 save did not preserve levels or species")
    if payload["autoBuy"]!=save["restored"]["autoBuy"]:
        raise AssertionError("v6 save automation drift")
    if float(payload["influenceMeters"])!=save["restored"]["meters"]:
        raise AssertionError("v6 save influence drift")
    close(payload["life"],save["restored"]["life"],"save v6 life")
    close(payload["lifetimeLife"],save["restored"]["lifetime"],"save v6 lifetime")
    checks+=6
    return checks


def compare_traces(snapshot,close):
    replay=Replay(snapshot)
    count=0
    for trace in snapshot["assertions"]["traces"]:
        if trace["seconds"]!=360 or trace["draw"]!=.25 or trace["policy"] not in (
            "idle","tree-first","balanced"):
            raise ValueError("Unsupported synthetic trace policy")
        expected=replay.trace(trace["policy"],trace["seconds"],trace["draw"])
        for actual,independent in zip(trace["checkpoints"],expected,strict=True):
            if actual["t"]!=independent["t"]:
                raise AssertionError("Time checkpoint mismatch")
            if actual["levels"]!=independent["levels"]:
                raise AssertionError(f"{trace['policy']} {actual['t']} level drift")
            if actual["pokemon"]!=independent["pokemon"]:
                raise AssertionError(f"{trace['policy']} {actual['t']} Pokemon arrival drift")
            for key in ("life","lifetime","radiusKm","rawMeters",
                        "influencePower","arrivalElapsed"):
                close(actual[key],independent[key],f"{trace['policy']} {actual['t']} {key}",rel=2e-6)
                count+=1
            if (actual["milestone"] is None)!=(independent["milestone"] is None):
                raise AssertionError("Influence milestone event drift")
            if actual["milestone"]:
                for key in ("atSeconds","startMeters","power","tree","root"):
                    close(actual["milestone"][key],independent["milestone"][key],
                          f"{trace['policy']} milestone {key}")
                    count+=1
            for typ in TYPES:
                close(actual["energy"][typ],independent["energy"][typ],
                      f"{trace['policy']} {actual['t']} {typ}")
                count+=1
    return count
