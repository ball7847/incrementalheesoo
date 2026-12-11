"""Regression checks for project policy and relative Markdown references.

This guards only documentation coherence, not gameplay or simulation readiness.
"""
from pathlib import Path
import re
import unittest
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
POLICY = ROOT / "docs" / "growth-model-first-mining.md"
DOCS = [
    POLICY,
    ROOT / "growth-models" / "README.md",
    ROOT / "growth-models" / "SEGMENT-TEMPLATE.md",
    ROOT / "comparisons" / "metric-contracts.md",
]
LOCAL_LINK = re.compile(r"(?<!!)\[[^]]+\]\(([^)]+)\)")


class GrowthModelFirstProtocolTest(unittest.TestCase):
    def test_required_guidance_exists(self):
        for path in DOCS:
            with self.subTest(path=path.relative_to(ROOT)):
                self.assertTrue(path.is_file(), f"missing protocol document: {path}")

    def test_all_local_links_resolve(self):
        for path in DOCS:
            content = path.read_text(encoding="utf-8")
            for target in LOCAL_LINK.findall(content):
                href = target.split("#", 1)[0].strip()
                if not href or href.startswith(("https://", "http://", "mailto:")):
                    continue
                with self.subTest(source=path.relative_to(ROOT), target=href):
                    self.assertTrue((path.parent / unquote(href)).is_file(),
                                    f"unresolved relative Markdown file: {path}: {target}")

    def test_policy_evidence_vs_model_and_safety_gate(self):
        text = POLICY.read_text(encoding="utf-8")
        for needle in ("E0", "E5", "M0", "M5", "start_state",
                       "numeric_simulation_ready", "runtime_effect_verified",
                       "unlock_verified", "time_to_event", "reference_comparison",
                       "Calculator Evolution", "Prestige Tree Rewritten",
                       "DodecaDragons", "Shark Incremental",
                       "Incremental Mass Rewritten", "Antimatter Dimensions"):
            with self.subTest(rule=needle):
                self.assertIn(needle, text)

    def test_active_entrypoints_link_policy(self):
        for path in ("README.md", "AGENTS.md", "HANDOVER.md", "ROADMAP.md",
                     "TASKS.md", "PROGRESS.md", "DECISIONS.md"):
            with self.subTest(path=path):
                self.assertIn("docs/growth-model-first-mining.md",
                              (ROOT / path).read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
