"""Read explicit numeric literal declarations in a pinned local game source file.

This is a bounded partial source adapter, NOT a JS interpreter or game logic
extractor. Source numbers can be mapped to declared economic paths only.
"""
import hashlib
from decimal import Decimal
from pathlib import Path
import re

from .experiments import replace_number
from .model import amount, build_model

_DECLARATION = re.compile(
    r"^\s*(?:export\s+)?(?:const|let|var)\s+([A-Za-z_$][\w$]*)\s*=\s*"
    r"([+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[Ee][+-]?\d+)?)\s*;?\s*(?://[^\r\n]*)?$",
    re.MULTILINE,
)
_NAMES = re.compile(r"^[A-Za-z_$][A-Za-z0-9_$]*$")
_SHA = re.compile(r"^[0-9a-f]{64}$")
_ALLOWED_PREFIX = ("/currencies/", "/actions/", "/milestones/",
                   "/prestiges/", "/boost_by_balance/")


def source_pinned_economy(config, manifest, *, source_root):
    """Read only mapped numeric literals after exact source-byte SHA validation.

    Mapping is explicit, existing economy parameter values must match source
    numeric declarations; unsupported syntax is an error, never guessed.
    """
    if not isinstance(manifest, dict) or set(manifest) != {
            "source_file", "sha256", "constants", "coverage"}:
        raise ValueError("Source manifest requires source_file, sha256, constants, coverage")
    if manifest["coverage"] != "numeric_literals_only":
        raise ValueError("Only numeric_literals_only source scope is supported")
    rel = manifest["source_file"]
    sha = manifest["sha256"]
    if not isinstance(rel, str) or not rel or not isinstance(sha, str) or not _SHA.fullmatch(sha):
        raise ValueError("Invalid relative source path or SHA-256")
    root = Path(source_root).resolve()
    src = (root / rel).resolve()
    if src == root or not src.is_relative_to(root) or src.suffix not in {".js", ".mjs", ".ts"}:
        raise ValueError("Expected a .js/.mjs/.ts source file under source root")
    if not src.is_file() or src.stat().st_size > 1_048_576:
        raise ValueError("Source must exist and be at most one MiB")
    content = src.read_bytes()
    actual_sha = hashlib.sha256(content).hexdigest()
    if actual_sha != sha:
        raise ValueError("Pinned source SHA-256 does not match current bytes")
    text = content.decode("utf-8")
    declarations = {}
    for match in _DECLARATION.finditer(text):
        declarations.setdefault(match.group(1), []).append((\n            match.group(2), text.count("\\n", 0, match.start()) + 1))
    mapping = manifest["constants"]
    if not isinstance(mapping, dict) or not 1 <= len(mapping) <= 16:
        raise ValueError("Map between one and sixteen source numeric constants")
    if len(set(mapping.values())) != len(mapping):
        raise ValueError("Each source constant must map to one economic parameter")
    audited = []
    for pointer, symbol in mapping.items():
        if not isinstance(pointer, str) or not pointer.startswith(_ALLOWED_PREFIX):
            raise ValueError("Only known economic JSON Pointer prefixes can be mapped")
        if not isinstance(symbol, str) or not _NAMES.fullmatch(symbol):
            raise ValueError("Invalid source constant name")
        found = declarations.get(symbol, [])
        if len(found) != 1:
            raise ValueError(f"Source constant is missing, computed or ambiguous: {symbol}")
        literal, line = found[0]\n        source_value = amount(literal)
        # Require the source to match the existing model field, so an author
        # cannot silently substitute a guessed formula or stale baseline.
        try:
            checked = replace_number(config, pointer, value=source_value)
            target = checked
            for part in pointer[1:].split("/"):
                target = target[part.replace("~1", "/").replace("~0", "~")]
        except (KeyError, IndexError, TypeError, ValueError) as exc:
            raise ValueError(f"Unknown or nonnumeric economic field: {pointer}") from exc
        # An integer-only schema field must not be silently truncated.
        if amount(target) != source_value:
            raise ValueError(f"Source value cannot be represented by field: {pointer}")
        # Confirm the original field equals its source literal.
        current = config
        try:
            for part in pointer[1:].split("/"):
                current = current[part.replace("~1", "/").replace("~0", "~")]
            original = amount(current)
        except (KeyError, IndexError, TypeError, ValueError) as exc:
            raise ValueError(f"Unknown or nonnumeric source mapping: {pointer}") from exc
        if original != source_value:
            raise ValueError(f"Model baseline disagrees with source literal: {pointer}")
        audited.append({"pointer": pointer, "source_symbol": symbol,
                        "source_value": source_value, "line": line,\n                        "source_literal": literal})
    build_model(config)
    return {
        "source_file": rel, "source_sha256": sha,
        "source_sha256_verified": True,
        "mapping": audited,
        "mapped_parameter_count": len(audited),
        "scope": "unique top-level JS numeric variable declarations only",
        "unsupported_behavior": "computed expressions, runtime state, formulas, hidden resets and UI logic",
        "original_runtime_verified": False,
        "complete_game_logic_extracted": False,
        "automatic_balance_ready": False,
    }
