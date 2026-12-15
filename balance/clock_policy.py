"""Explicit wall, online, paused and offline-production accounting (P4).

Economic credit is a declared equivalent, not inferred from a real-world
elapsed calendar duration. No source-game offline formula is assumed.
"""
from decimal import Decimal
from .model import amount


def account_clock_sessions(sessions):
    """Analyze ordered, explicitly declared session durations in seconds.

    Offline 'production_multiplier' and optional 'credit_cap_seconds' must
    be provided by the caller; these are NOT elapsed game clock seconds.
    """
    if not isinstance(sessions, list) or not sessions:
        raise ValueError("At least one session is required")
    total = Decimal(0)
    online = Decimal(0)
    inactive = Decimal(0)
    offline_elapsed = Decimal(0)
    offline_equivalent = Decimal(0)
    manual = Decimal(0)
    manual_known = True
    rows = []
    for index, raw in enumerate(sessions):
        if not isinstance(raw, dict):
            raise ValueError("Each session must be an object")
        mode = raw.get("mode")
        if mode not in ("online", "offline", "closed"):
            raise ValueError("Unknown session mode")
        allowed = {"mode", "duration_seconds"}
        if mode == "online":
            allowed |= {"manual_seconds"}
        if mode == "offline":
            allowed |= {"production_multiplier", "credit_cap_seconds"}
        if set(raw) - allowed or "duration_seconds" not in raw:
            raise ValueError("Unexpected/missing session fields")
        seconds = amount(raw["duration_seconds"])
        if seconds == 0:
            raise ValueError("Zero-length session is ambiguous")
        credited = Decimal(0)
        if mode == "online":
            online += seconds
            if "manual_seconds" in raw:
                active = amount(raw["manual_seconds"])
                if active > seconds:
                    raise ValueError("Manual time exceeds online session")
                manual += active
            else:
                manual_known = False
            credited = seconds
        elif mode == "offline":
            if "production_multiplier" not in raw:
                raise ValueError("Offline production rate must be explicit")
            multiplier = amount(raw["production_multiplier"])
            if multiplier > 1:
                raise ValueError("Offline multiplier >1 needs a dedicated source rule")
            capped = seconds
            if "credit_cap_seconds" in raw:
                capped = min(seconds, amount(raw["credit_cap_seconds"]))
            offline_elapsed += seconds
            credited = capped * multiplier
            offline_equivalent += credited
        else:
            inactive += seconds
        rows.append({
            "index": index, "mode": mode,
            "wall_seconds": seconds,
            "production_equivalent_seconds": credited,
        })
        total += seconds
    return {
        "wall_elapsed_seconds": total,
        "online_game_clock_seconds": online,
        "offline_wall_seconds": offline_elapsed,
        "closed_wall_seconds": inactive,
        "offline_production_equivalent_seconds": offline_equivalent,
        "total_production_equivalent_seconds": online + offline_equivalent,
        "manual_interaction_seconds": manual if manual_known else None,
        "sessions": rows,
        "actual_completion_time_observed": False,
        "real_world_player_policy_verified": False,
        "source_game_offline_rule_verified": False,
        "caveat": (
            "Production-equivalent seconds are a user-specified modeling "
            "assumption, not elapsed active game seconds or measured playtime."
        ),
    }
