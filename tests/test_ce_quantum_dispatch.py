import unittest

from balance.ce_quantum_dispatch import quantum_dispatch_contract, project_quantum_dispatch, IDS


class CEQuantumDispatchTests(unittest.TestCase):
    def test_source_cost_and_order(self):
        c = quantum_dispatch_contract()
        self.assertEqual([r["base_capacity"] for r in c["rules"]], [1,4,10,17,26,86,4000])
        result = project_quantum_dispatch(0, IDS, [1]*7)
        self.assertEqual([(r["operation"], r["argument"]) for r in result["calls"]],
                         [("shopBuy",i) for i in range(5)] + [("reboot",None)]
                         + [("researchBuy",i) for i in range(3)]
                         + [("quantum",None),("singularity",None)])
        self.assertFalse(result["downstream_state_mutations_simulated"])
        self.assertIsNone(result["elapsed_game_seconds"])
        self.assertFalse(result["automatic_balance_ready"])

    def test_research_phases_and_repeat(self):
        for tick in range(20):
            result = project_quantum_dispatch(tick, ["53","54","55"], [1]*7)
            actual = [r["argument"] for r in result["calls"]]
            expected = {0:[0,1,2],8:[6,7],9:[3,4,5]}.get(tick%10, [])
            self.assertEqual(actual, expected)

    def test_owned_and_toggle_both_required(self):
        self.assertEqual(project_quantum_dispatch(0, [], [1]*7)["calls"], [])
        self.assertEqual(project_quantum_dispatch(0, IDS, [0]*7)["calls"], [])
        self.assertEqual(project_quantum_dispatch(0, ["52","56"], [1]*7)["calls"], [
            {"upgrade":"52","operation":"reboot","argument":None},
            {"upgrade":"56","operation":"quantum","argument":None}])

    def test_bad_tick_or_toggle_rejected(self):
        for tick in [-1, 0.5, True]:
            with self.assertRaises(ValueError):
                project_quantum_dispatch(tick, IDS, [1]*7)
        for toggles in [[1]*6,[2]*7,["1"]*7,[1.0]*7]:
            with self.assertRaises(ValueError):
                project_quantum_dispatch(0, IDS, toggles)


if __name__ == "__main__":
    unittest.main()
