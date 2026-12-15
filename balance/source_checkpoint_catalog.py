"""Read-only verified checkpoint catalog adapter for localhost workbench."""
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "growth-models/source_event_checkpoint_index.py"
CATALOG = ROOT / "growth-models/source-event-checkpoints.json"


def evaluate_source_checkpoint_catalog(spec):
    if not isinstance(spec, dict) or spec:
        raise ValueError("Source checkpoint catalog accepts only an empty specification")
    loader = spec_from_file_location("source_event_checkpoint_index", SOURCE)
    module = module_from_spec(loader)
    loader.loader.exec_module(module)
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    result = module.validate_checkpoint_catalog(catalog, root=ROOT)
    return {**result, "user_game_changes_applied": False}
