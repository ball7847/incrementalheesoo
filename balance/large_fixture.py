"""Deterministic synthetic economy for stress and regression, never a mined original.

30 producers + 50 upgrades + 20 specialty machines, 3 currencies,
4 milestones and 1 Prestige. Reuse this across repeatable impact tests.
"""


def synthetic_economy(*, producers=30, upgrades=50, specials=20,
                      duration=100, step=1):
    if not all(type(value) is int and value >= 0
               for value in (producers, upgrades, specials)):
        raise ValueError("Counts must be nonnegative integers")
    if producers + upgrades + specials > 500:
        raise ValueError("Synthetic test fixture limited to 500 actions")
    actions = {}
    for i in range(producers):
        actions[f"producer_{i:02d}"] = {
            "cost": {"coins": str(i + 1)},
            "max_level": 1,
            "production": {"coins": str(1 + i / 20)},
            "requires": ["m10"] if i >= 15 else [],
        }
    for i in range(upgrades):
        actions[f"upgrade_{i:02d}"] = {
            "cost": {"coins": str(3 + i)},
            "max_level": 1,
            "multiplier": {"coins": "1.005"},
            "requires": ["m20"] if i >= 25 else [],
        }
    for i in range(specials):
        actions[f"special_{i:02d}"] = {
            "cost": {"coins": str(4 + i), "tokens": "1"},
            "max_level": 1,
            "production": {"coins": "0.25", "tokens": "0.5"},
            "requires": ["m40"] if i >= 10 else [],
        }
    return {
        "name": "SYNTHETIC 100-action linked-economy (not original gameplay)",
        "precision": 48,
        "currencies": {
            "coins": {"initial": "10", "rate": "2", "reset_to": "0"},
            "tokens": {"initial": "5", "rate": "1"},
            "legacy": {},
        },
        "actions": actions,
        "milestones": {
            "m10": {"currency": "coins", "threshold": "10"},
            "m20": {"currency": "coins", "threshold": "20", "requires": ["m10"]},
            "m40": {"currency": "coins", "threshold": "40", "requires": ["m20"]},
            "m80": {"currency": "coins", "threshold": "80", "requires": ["m40"]},
        },
        "prestiges": {
            "ascend": {
                "currency": "coins", "threshold": "2000",
                "reward": "legacy", "exponent": "1",
                "reset_currencies": ["coins"], "reset_actions": [],
            },
        },
        "simulation": {"duration": str(duration), "step": str(step),
                       "policy": {"mode": "priority", "priority": []}},
    }


def default_impact_spec(config):
    all_actions = list(config.get("actions", {}))
    return {
        "goals": {"m40": "35", "m80": "80"},
        "comparison_currency": "coins",
        "checkpoints_seconds": ["0", "20", "50", "100"],
        "policies": [
            {"name": "producers-first", "mode": "priority",
             "priority": all_actions, "max_per_step": 100},
            {"name": "specials-first", "mode": "priority",
             "priority": list(reversed(all_actions)), "max_per_step": 100},
        ],
        "scenarios": [
            {"name": "higher-base-production",
             "changes": {"/currencies/coins/rate": "3"}},
            {"name": "higher-first-producer",
             "changes": {"/actions/producer_00/production/coins": "2"}},
        ],
    }
