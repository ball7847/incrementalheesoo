"""SHA-pinned original reset-state observations for local-only workbench."""
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import json

ROOT=Path(__file__).resolve().parents[1]
SCRIPT=ROOT/"growth-models/original_reset_boundary_catalog.py"
INDEX=ROOT/"growth-models/original-reset-boundaries.json"


def evaluate_original_reset_boundaries(spec):
    if not isinstance(spec,dict) or spec:
        raise ValueError("Original reset query accepts only empty specification")
    spec_=spec_from_file_location("original_reset_boundary_catalog",SCRIPT)
    module=module_from_spec(spec_)
    spec_.loader.exec_module(module)
    return module.verify_original_reset_boundaries(
        json.loads(INDEX.read_text(encoding="utf-8")),root=ROOT)
