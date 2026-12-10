import json
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[1]

class SharkPurchaseScopeTest(unittest.TestCase):
    def test_four_pinned_source_purchase_interactions(self):
        rows=json.loads((ROOT/'games/shark/purchase-records.json').read_text())
        cost=json.loads((ROOT/'games/shark/cost-records.json').read_text())
        target='shark/inventory/SHARK_UPGRADES/s1'
        self.assertIn(target,{r['id'] for r in cost})
        self.assertEqual(len(rows),4)
        self.assertEqual(len({r['id'] for r in rows}),4)
        for r in rows:
            self.assertEqual(r['kind'],'interaction')
            self.assertEqual(r['status'],'VERIFIED')
            self.assertEqual(r['basis'],'runtime')
            self.assertFalse(r['data']['numeric_simulation_ready'])
            self.assertTrue(all(edge['target_id'] in {costrow['id'] for costrow in cost} for edge in r['links']))
            self.assertIn(r['data']['verification']['command'],
                          ('node games/shark/purchase-s1-probe.cjs --check',
                           'node games/shark/purchase-s2-p1-probe.cjs --check'))

    def test_s1_source_trace_is_reproducible(self):
        cases=json.loads((ROOT/'games/shark/purchase-s1-cases.json').read_text())['cases']
        self.assertEqual(len(cases),8)
        low=cases[1]
        self.assertEqual((low['shark_level'],low['initial_fish']), (2,100))
        self.assertEqual(low['after']['level'],'0')
        normal=cases[3]
        self.assertEqual(normal['after'],{'fish':'0','level':'1'})
        bulk=cases[5]
        self.assertEqual((bulk['after']['level'],bulk['after']['fish']),
                         ('25','15.026732419237192'))


if __name__=='__main__':
    unittest.main()
