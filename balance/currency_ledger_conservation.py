"""Exact conservation check for bounded synthetic currency accounting."""
from decimal import Decimal

INFLOW = ("produced", "reset_reward")
OUTFLOW = ("spent_manual", "spent_automatic", "spent_layer",
           "spent_automation", "spent_speed", "reset_wiped")
FIELDS = INFLOW + OUTFLOW


def reconcile_currency_ledger(initial_balances, final_balances, ledger):
    """Validate every currency: initial + inflow - spend - wipe == final.

    No tolerance, no float conversions, no interpolated real-world claims.
    """
    if not isinstance(initial_balances, dict) or not isinstance(final_balances, dict):
        raise ValueError("Currency conservation requires complete balance maps")
    if not isinstance(ledger, dict) or set(ledger) != set(initial_balances) or set(ledger) != set(final_balances):
        raise ValueError("Ledger currencies must match initial and final state")
    rows = {}
    for key in sorted(initial_balances):
        flow = ledger[key]
        if not isinstance(flow, dict) or set(flow) != set(FIELDS):
            raise ValueError("Currency ledger has missing or unknown flow channels")
        initial, final = Decimal(initial_balances[key]), Decimal(final_balances[key])
        if not initial.is_finite() or not final.is_finite() or initial < 0 or final < 0:
            raise ValueError("Currency balances must be finite and nonnegative")
        if any(not isinstance(v, Decimal) or not v.is_finite() or v < 0 for v in flow.values()):
            raise ValueError("Currency flow entries must be nonnegative finite Decimal")
        incoming = sum((flow[f] for f in INFLOW), Decimal(0))
        outgoing = sum((flow[f] for f in OUTFLOW), Decimal(0))
        expected = initial + incoming - outgoing
        difference = final - expected
        if difference != 0:
            raise ValueError("Currency conservation mismatch for " + key)
        rows[key] = {
            "initial": initial,
            "produced": flow["produced"],
            "reset_reward": flow["reset_reward"],
            "purchase_spend": sum((flow[f] for f in OUTFLOW if f != "reset_wiped"), Decimal(0)),
            "reset_wiped": flow["reset_wiped"],
            "final": final,
            "reconstructed_final": expected,
            "difference": difference,
            "balanced": True,
        }
    return {
        "status": "exact_synthetic_currency_conservation",
        "all_balanced": True,
        "currencies": rows,
        "original_game_parity_verified": False,
        "automatic_balance_ready": False,
    }
