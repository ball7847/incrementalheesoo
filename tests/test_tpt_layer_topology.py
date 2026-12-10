import json
from pathlib import Path
import unittest

from games.tpt.build_layer_topology import build


ROOT = Path(__file__).resolve().parents[1]


class PrestigeTreeLayerTopologyTest(unittest.TestCase):
    def test_pinned_layer_topology_is_reproducible(self):
        result = build()
        saved = json.loads((ROOT / "games/tpt/layer-topology.json").read_text(encoding="utf-8"))
        self.assertEqual(result, saved)
        self.assertEqual(len(result["nodes"]), 28)
        self.assertEqual(len(result["edges"]), 59)
        self.assertEqual(sum(e["type"] == "branch" for e in result["edges"]), 45)
        self.assertEqual(sum(e["type"] == "unlock_order" for e in result["edges"]), 14)
        self.assertFalse(result["verified_gameplay_reset_semantics"])

    def test_all_links_have_known_targets_without_losing_qualifiers(self):
        topology = build()
        known = {n["id"] for n in topology["nodes"]}
        self.assertEqual(len(known), 28)
        for edge in topology["edges"]:
            self.assertIn(edge["from"], known)
            self.assertIn(edge["to"], known)
        pairs = {(e["from"], e["to"], tuple(e["qualifier"])) for e in topology["edges"]}
        self.assertIn(("ps", "h", (2,)), pairs)
        self.assertIn(("ai", "id", (3,)), pairs)

    def test_has_seven_source_rows(self):
        rows = {n["row"] for n in build()["nodes"]}
        self.assertEqual(rows, set(range(7)))


if __name__ == "__main__":
    unittest.main()
