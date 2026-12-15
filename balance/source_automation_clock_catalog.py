"""Local read-only source-verified automation clock comparison."""
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "growth-models/source_automation_clock_contracts.py"
INDEX = ROOT / "growth-models/source-automation-clock-contracts.json"


def evaluate_source_automation_contracts(spec):
    if not isinstance(spec, dict) or spec:
        raise ValueError("Only an empty source automation request is accepted")
    loader = spec_from_file_location("source_automation_clock_contracts", SCRIPT)
    mod = module_from_spec(loader)
    loader.loader.exec_module(mod)
    return mod.validate_automation_contracts(
        json.loads(INDEX.read_text(encoding="utf-8")), root=ROOT)
