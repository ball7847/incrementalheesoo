"""Verified-formula adapter for a pinned PokeTree rules snapshot.

PokeTree uses break_eternity.js. Decimal can represent the early-game tested
range, but is NOT numerically identical to break_eternity in all magnitudes.
"""
from dataclasses import dataclass, field
from decimal import Decimal, localcontext
import json
import os
import math
from pathlib import Path

REFERENCE = Path(__file__).with_name("reference.json")
TYPES = ("normal","fire","water","electric","grass","ice","fighting",
         "poison","ground","flying","psychic","bug","rock","ghost",
         "dragon","dark","steel","fairy")
ZERO = Decimal(0)


def d(value):
    result = Decimal(str(value))
    if not result.is_finite() or result < ZERO:
        raise ValueError("Expected finite nonnegative number")
    return result


def load_reference(path=None):
    path=Path(path or os.environ.get("POKETREE_REFERENCE",REFERENCE))
    raw=json.loads(path.read_text(encoding="utf-8"))
    if raw.get("schema")!="poketree-snapshot-v1":
        raise ValueError("Unsupported PokeTree snapshot")
    if not 1<=len(raw["species"])<=300 or len({s["id"] for s in raw["species"]})!=len(raw["species"]):
        raise ValueError("Unexpected Pokemon roster")
    if set(raw["energy_gate"]["types"])!={"tree","leaves","root"}:
        raise ValueError("Unexpected energy gate types")
    return raw


@dataclass
class State:
    gp: Decimal = ZERO
    lifetime: Decimal = ZERO
    levels: dict = field(default_factory=lambda:{"tree":0,"leaves":0,"root":0})
    pokemon: dict = field(default_factory=dict)
    energy: dict = field(default_factory=lambda:{t:ZERO for t in TYPES})
    arrival_elapsed: float = 0.0


class Model:
    def __init__(self, config=None):
        self.config=config or load_reference()
        self.species=tuple(self.config["species"])
        self.by_id={s["id"]:s for s in self.species}

    def cost(self,upgrade,level):
        if upgrade not in self.config["costs"] or not isinstance(level,int) or level<0 or level>=self.config["max_upgrade_level"]:
            raise ValueError("Invalid upgrade or level")
        c=self.config["costs"][upgrade]
        return d(c["base"])*d(c["geometric"])**level*d(c["quadratic"])**(level*level)

    def upgrade_costs(self,upgrade,level):
        gp=self.cost(upgrade,level)
        gate=self.config["energy_gate"]
        target=level+1
        amount=(d(gate["base_cost"])*d(gate["geometric"])**(target-gate["first_target_level"])
                if target>=gate["first_target_level"] else ZERO)
        return gp,gate["types"][upgrade],amount

    def growth_rate(self,state):
        levels=state.levels
        with localcontext() as ctx:
            ctx.prec=60
            return d(self.config["base_growth_per_second"])*(d(levels["tree"]+1)**d(self.config["tree_production_power"]))*(d(1)+d(self.config["leaves_additive_bonus"])*levels["leaves"])

    def radius(self,state):
        p=self.config["influence"]; tl=state.levels["tree"];rl=state.levels["root"]
        return math.sqrt(p["base"]+tl*p["tree"]+rl*p["root"]+tl*rl*p["synergy"])

    def interval(self,radius):
        a=self.config["arrival"];r0=math.sqrt(a["initial_radius_power"])
        return a["initial_interval_seconds"]*math.exp(-math.log(a["initial_interval_seconds"]/a["anchor_interval_seconds"])*(radius-r0)/(a["anchor_radius_km"]-r0))

    def eligible(self,state,radius=None):
        r=self.radius(state) if radius is None else radius
        out=[]
        for s in self.species:
            q=s["requires"]
            if "tree" in q and state.levels["tree"]<q["tree"]:continue
            if "leaves" in q and state.levels["leaves"]<q["leaves"]:continue
            if "root" in q and state.levels["root"]<q["root"]:continue
            if "radius" in q and r<q["radius"]:continue
            if "lifetimeGP" in q and state.lifetime<d(q["lifetimeGP"]):continue
            if "pokemon" in q and any(state.pokemon.get(k,0)<n for k,n in q["pokemon"].items()):continue
            if "pokemonAny" in q and not any(state.pokemon.get(k,0)>=n for k,n in q["pokemonAny"].items()):continue
            if "region" in q:raise NotImplementedError("Region unlock not implemented in current game")
            out.append(s)
        return out

    @staticmethod
    def weight(n):
        if not isinstance(n,int) or n<0:raise ValueError("Invalid count")
        if n==0:return 1
        if n==1:return 2
        if n==2:return 5
        return 5+math.isqrt(n-2)

    def draw(self,candidates,counts,rng):
        total=sum(self.weight(counts.get(s["id"],0)) for s in candidates)
        pick=rng.random()*total
        for s in candidates:
            pick-=self.weight(counts.get(s["id"],0))
            if pick<0:return s["id"]
        return candidates[-1]["id"]

    def energy_rates(self,state):
        rates={t:0 for t in TYPES}
        for sid,n in state.pokemon.items():
            for t in self.by_id[sid]["types"]:rates[t]+=n
        return rates

    def can_buy(self,state,upgrade):
        gp,t,energy=self.upgrade_costs(upgrade,state.levels[upgrade])
        return state.gp>=gp and state.energy[t]>=energy

    def buy(self,state,upgrade):
        if not self.can_buy(state,upgrade):return False
        gp,t,energy=self.upgrade_costs(upgrade,state.levels[upgrade])
        state.gp-=gp
        state.energy[t]-=energy
        state.levels[upgrade]+=1
        return True
