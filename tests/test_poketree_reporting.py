import unittest
from integrations.poketree.model import Model
from integrations.poketree.reporting import audit_dependencies,cohort_report,markdown_report
from integrations.poketree.simulation import experiment


class ResearchDiagnosticsTests(unittest.TestCase):
    def test_level20_energy_supply_has_independent_pre_gate_sources(self):
        a=audit_dependencies()
        self.assertTrue(a["all_open"])
        self.assertIn("rattata",a["checks"]["tree"]["independent_pre_gate_sources"])
        self.assertIn("bulbasaur",a["checks"]["leaves"]["independent_pre_gate_sources"])
        self.assertIn("geodude",a["checks"]["root"]["independent_pre_gate_sources"])
        self.assertEqual(a["scope"],"structural prerequisite check only; no guaranteed acquisition time")

    def test_unobserved_species_has_no_invented_median(self):
        cases=experiment(policies=("idle","tree-first"),seeds=(0,),horizon=60)
        r=cohort_report(cases)
        self.assertIsNone(r["policies"]["idle"]["capture"]["eevee"]["conditional_median_game_seconds"])
        self.assertEqual(r["policies"]["idle"]["capture"]["eevee"]["right_censored_trials"],1)
        self.assertIn("rattata",markdown_report(r))
        self.assertTrue(all("observed" in x for x in r["policies"]["idle"]["capture"].values()))


if __name__=="__main__":unittest.main()
