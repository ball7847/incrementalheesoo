"""Evidence-constrained first stage timestamps of synthetic automations.

Stage times are game seconds from actually emitted events, NEVER inferred
from source declarations or converted into wall-clock or saved manual inputs.
"""
STAGES = {
    "automation_unlock": "first_unlock_game_seconds",
    "automation_purchase": "first_acquisition_game_seconds",
    "automation_granted": "first_acquisition_game_seconds",
    "automation_activation": "first_activation_game_seconds",
    "automatic_action": "first_successful_purchase_game_seconds",
}


def collect_automation_stages(structure, events, duration):
    declared = structure["automations"]
    stages = {ident: {
        "id": ident, "target": item["target"],
        "acquisition_kind": item.get("acquisition", "paid"),
        "first_unlock_game_seconds": None,
        "first_acquisition_game_seconds": None,
        "first_activation_game_seconds": None,
        "first_successful_purchase_game_seconds": None,
        "successful_purchase_events": 0,
        "successful_levels_purchased": 0,
    } for ident, item in declared.items()}
    for event in events:
        field = STAGES.get(event["type"])
        if field is None:
            continue
        ident = event["id"]
        if ident not in stages:
            raise ValueError("Unknown automation in observed stage event")
        row = stages[ident]
        if row[field] is None:
            row[field] = event["time"]
        if event["type"] == "automatic_action":
            row["successful_purchase_events"] += 1
            row["successful_levels_purchased"] += event.get("levels_bought", 1)
    for ident, row in stages.items():
        observed = [row[key] for key in (
            "first_unlock_game_seconds", "first_acquisition_game_seconds",
            "first_activation_game_seconds", "first_successful_purchase_game_seconds")]
        if any(a is not None and b is not None and a > b
               for a, b in zip(observed, observed[1:])):
            raise ValueError("Automation first-stage timestamps out of order")
        if row["successful_purchase_events"] and any(t is None for t in observed):
            raise ValueError("Automatic purchase without observed earlier lifecycle stages")
        row["right_censored_at_game_seconds"] = duration
        row["unobserved_stage_keys"] = [
            key for key in ("first_unlock_game_seconds",
                            "first_acquisition_game_seconds",
                            "first_activation_game_seconds",
                            "first_successful_purchase_game_seconds")
            if row[key] is None
        ]
        row["source_game_parity_verified"] = False
        row["manual_input_replacement_proven"] = False
    return stages
