"""Evidence-derived CE Quantum automation *capacity* accounting experiment.

Works from pinned mined records, not source runtime. Only seven automation
upgrade capacity costs are modeled; purchase prerequisites remain unknown.
"""
from decimal import Decimal

from .ce_automation_contract import ce_automation_contract
from .model import amount

def allocate_ce_automation_capacity(capacity, sequence, *, challenge=None, root=None):
    """Simulate allocation among CE's seven recorded automation Quantum IDs.

    A capacity-allocation thought experiment, NOT an original purchase engine.
    The caller must separately supply original unlock prerequisites to claim
    that any sequence is actually executable in CE.
    """
    capacity = amount(capacity)
    if not isinstance(sequence, list):
        raise ValueError("Sequence must be a list of source IDs")
    if challenge is not None and (isinstance(challenge, bool) or
                                  not isinstance(challenge, int) or challenge < 0):
        raise ValueError("Challenge must be a nonnegative integer or null")
    contract = ce_automation_contract(**({"root": root} if root is not None else {}))
    by_id = {x["source_id"]: x for x in contract["quantum_automation_unlocks"]}
    allocated = Decimal(0)
    purchased = set()
    events = []
    for source_id in sequence:
        if source_id not in by_id:
            raise ValueError(f"Unknown CE quantum automation: {source_id}")
        if source_id in purchased:
            raise ValueError("The same Quantum upgrade cannot be allocated twice")
        record = by_id[source_id]
        price = amount(record["base_capacity_requirement"])
        if challenge in record["challenge_cost_modifier_recorded"]["challenges"]:
            price *= 2
        available = capacity - allocated
        affordable = price <= available
        events.append({
            "source_id": source_id,
            "capacity_requirement": str(price),
            "used_before": str(allocated),
            "capacity_total": str(capacity),
            "affordable_under_capacity_only": affordable,
            "availability_under_original_unlock_rules": None,
        })
        if affordable:
            allocated += price
            purchased.add(source_id)
    return {
        "capacity_total": str(capacity),
        "capacity_allocated": str(allocated),
        "capacity_remaining": str(capacity - allocated),
        "original_qubit_quantity_after_allocation": None,
        "allocated_source_ids": sorted(purchased),
        "events": events,
        "original_unlock_and_execution_verified": False,
        "status": "source_record_capacity_accounting_scenario_only",
        "automatic_balance_ready": False,
    }
