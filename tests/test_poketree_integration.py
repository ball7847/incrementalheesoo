"""PokeTree integration contract, deterministic first run and economy regression."""
from dataclasses import replace
from decimal import Decimal
import math
import unittest

from integrations.poketree.model import Model, State, d, load_reference
from integrations.poketree.simulation import Options, simulate, experiment


class SourceRules(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m=Model()

    def test_source_snapshot_has_pinned_provenance(self):
        c=load_reference()
        self.assertGreaterEqual(len(c["species"]),14)
        self.assertEqual(c["source"]["repository"],"ball7847/poketreeincremental")
        self.assertEqual(len(c["source"]["commit"]),40)
        self.assertEqual(c["energy_gate"]["types"],{"tree":"normal","leaves":"grass","root":"ground"})

    def test_prices_and_additive_leaf(self):
        m=self.m
        self.assertEqual(m.cost("tree",0),Decimal(m.config["costs"]["tree"]["base"]))
        self.assertEqual(m.cost("leaves",0),Decimal(m.config["costs"]["leaves"]["base"]))
        self.assertEqual(m.cost("root",0),Decimal(m.config["costs"]["root"]["base"]))
        s=State();s.levels["leaves"]=10
        self.assertEqual(m.growth_rate(s),Decimal(1)+Decimal(10)*Decimal(m.config["leaves_additive_bonus"]))
        self.assertGreater(m.cost("root",5),m.cost("root",4))

    def test_radius_and_arrival_anchors(self):
        m=self.m
        s=State()
        self.assertAlmostEqual(m.radius(s),math.sqrt(.12))
        self.assertAlmostEqual(m.interval(m.radius(s)),60)
        self.assertAlmostEqual(m.interval(10),1)
        s.levels.update(tree=20,root=20)
        self.assertAlmostEqual(m.radius(s),1)

    def test_mankey_ir1_without_tl(self):
        m=self.m;s=State()
        self.assertNotIn("mankey",[x["id"] for x in m.eligible(s,.999)])
        self.assertIn("mankey",[x["id"] for x in m.eligible(s,1)])

    def test_and_or_unlock(self):
        m=self.m;s=State()
        s.pokemon["weedle"]=1
        self.assertIn("spearow",[x["id"] for x in m.eligible(s)])
        s.pokemon.clear();s.pokemon["caterpie"]=1
        self.assertIn("spearow",[x["id"] for x in m.eligible(s)])
        s.pokemon.clear()
        for id in ("bulbasaur","charmander","squirtle"):s.pokemon[id]=1
        self.assertTrue({"eevee","pikachu"}<=set(x["id"] for x in m.eligible(s)))
        s.pokemon.pop("charmander")
        self.assertFalse({"eevee","pikachu"} & set(x["id"] for x in m.eligible(s)))

    def test_no_candidates_then_thresholds(self):
        m=self.m;s=State()
        self.assertFalse(m.eligible(s))
        s.levels["tree"]=8
        self.assertEqual([x["id"] for x in m.eligible(s)],["rattata"])
        s.levels["leaves"]=10
        self.assertIn("pidgey",[x["id"] for x in m.eligible(s)])
        s.lifetime=d(2000)
        self.assertIn("weedle",[x["id"] for x in m.eligible(s)])
        s.levels["tree"]=16
        self.assertIn("bulbasaur",[x["id"] for x in m.eligible(s)])
        self.assertNotIn("pikachu",[x["id"] for x in m.eligible(s)])
        s.levels["root"]=10
        self.assertIn("geodude",[x["id"] for x in m.eligible(s)])

    def test_weights_and_dual_type_rates(self):
        m=self.m
        self.assertEqual([m.weight(i) for i in (0,1,2,3,4,6,18,102)],[1,2,5,6,6,7,9,15])
        s=State(pokemon={"bulbasaur":3,"geodude":2})
        rates=m.energy_rates(s)
        for k,n in {"grass":3,"poison":3,"rock":2,"ground":2}.items():
            self.assertEqual(rates[k],n)

    def test_gates_and_atomic_payment(self):
        m=self.m
        for u,t in (("tree","normal"),("leaves","grass"),("root","ground")):
            gate=m.config["energy_gate"]
            boundary=gate["first_target_level"]
            self.assertEqual(m.upgrade_costs(u,boundary-2)[2],0)
            gp,typ,energy=m.upgrade_costs(u,boundary-1)
            self.assertEqual(typ,t);self.assertEqual(energy,Decimal(gate["base_cost"]))
            self.assertEqual(m.upgrade_costs(u,boundary)[2],Decimal(gate["base_cost"])*Decimal(gate["geometric"]))
            s=State(gp=gp,levels={"tree":0,"leaves":0,"root":0})
            s.levels[u]=boundary-1
            self.assertFalse(m.buy(s,u))
            self.assertEqual(s.gp,gp)
            s.energy[t]=energy
            self.assertTrue(m.buy(s,u))
            self.assertEqual(s.levels[u],boundary)
            self.assertEqual(s.energy[t],0)
            self.assertEqual(s.gp,0)

    def test_invalid_reference_and_inputs(self):
        m=self.m
        with self.assertRaises(ValueError):m.cost("root",-1)
        with self.assertRaises(ValueError):m.weight(-1)
        with self.assertRaises(ValueError):d("NaN")


class SimulationTests(unittest.TestCase):
    def test_idle_initial_no_species_clock_does_not_tick(self):
        r=simulate(options=Options(horizon=60,policy="idle",seed=0))
        self.assertEqual(r["final"]["pokemon"],{})
        self.assertEqual(r["final"]["arrival_elapsed_seconds"],0)
        self.assertEqual(r["accounting"]["no_species_seconds"],60)
        self.assertEqual(Decimal(r["final"]["gp"]),Decimal(60))

    def test_seed_reproducibility_and_economy_accounting(self):
        opt=Options(horizon=240,seed=4,policy="balanced",step=1,sample_every=60)
        first=simulate(options=opt); second=simulate(options=opt)
        self.assertEqual(first,second)
        final=first["final"]; accounting=first["accounting"]
        self.assertLess(abs((Decimal(final["gp"])+sum(map(Decimal,accounting["spent_gp"].values())))-Decimal(final["lifetime_gp"])),Decimal("1e-20"))
        self.assertEqual(accounting["arrivals"],sum(final["pokemon"].values()))
        self.assertEqual(len(first["samples"]),4)
        self.assertEqual(first["metadata"]["source"]["commit"],Model().config["source"]["commit"])

    def test_inactive_and_active_investment_policy_comparison(self):
        idle=simulate(options=Options(horizon=120,policy="idle",event_limit=0))
        active=simulate(options=Options(horizon=120,policy="tree-first",event_limit=0))
        self.assertEqual(idle["final"]["levels"],{"tree":0,"leaves":0,"root":0})
        self.assertGreater(active["final"]["levels"]["tree"],0)
        self.assertEqual(active["events"],[])
        self.assertGreaterEqual(active["truncated_events"],0)

    def test_portfolio_tracks_unobserved_without_fabricating_times(self):
        r=experiment(policies=("idle","tree-first"),seeds=(0,1),horizon=60)
        self.assertEqual(len(r["cases"]),4)
        self.assertEqual(r["summary"]["idle"]["first_captures_observed"]["eevee"],0)
        self.assertNotIn("eevee",r["cases"][0]["first_capture"])

    def test_fixed_draw_determinism(self):
        opt=Options(horizon=240,policy="tree-first",fixed_draw=.25)
        self.assertEqual(simulate(options=opt),simulate(options=opt))
        with self.assertRaises(ValueError):simulate(options=Options(fixed_draw=1))

    def test_invalid_budget_and_policies_rejected(self):
        with self.assertRaises(ValueError):simulate(options=Options(step=1.5))
        with self.assertRaises(ValueError):simulate(options=Options(policy="optimal"))
        with self.assertRaises(ValueError):experiment(seeds=tuple(range(21)),policies=("idle","balanced","gate-aware"))
        with self.assertRaises(ValueError):simulate(options=Options(horizon=86401))


if __name__=="__main__":
    unittest.main()
