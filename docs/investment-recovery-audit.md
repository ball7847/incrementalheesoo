# Limited investment cash-recovery audit (2026-12-15)

## Purpose

For a **user-defined economy**, compare an investor policy to a named baseline with
identical start economy, deterministic step, time horizon and engine. A purchase
is only analyzed after a genuine purchase event has been observed.

Run:

```sh
python -m balance investment-recovery \
  balance/examples/investment-recovery-economy.json \
  balance/examples/investment-recovery-policies.json \
  --action machine --currency coins
```

Synthetic fixture: baseline production = 1 coin/s; machine cost = 4 coins,
adds 1 coin/s; purchased at game-second 4, post-purchase cash = 0 versus
baseline cash = 4. At second 8, liquid cash balances become equal.
Recovery measured from purchase = 8 - 4 = 4 game-seconds.

The output includes first purchase level-based **actual configured cost**,
post-action production delta, gap in spendable balance at purchase, and first
sample where investor liquid balance equals/exceeds the baseline. If the horizon
ends first, the recovery time is null (right-censored).

## Limits

- This is **policy-relative liquid cash parity**, not asset liquidation,
  lifetime profit, marginal causal return or an assertion of optimal strategy.
- A policy can make other purchases; the audit flags that possible confounding.
  A pre-purchase cash difference is reported separately.
- A reset after purchase makes recovery **confounded_by_reset** and suppresses
  a recovery time. Analyze reset effects with policy-portfolio instead.
- The sample clock is game seconds and the phase is post-actions,
  pre-production. Crossing occurs only at the modeled grid; continuous-time
  breakeven is not asserted.
- A source game or native CE trace is **not** loaded by this command.
  `original_runtime_verified=false` and `automatic_balance_ready=false`.
  CE's 5 policy aggregate validations establish purchase times, terminal Money
  and rate, but do not themselves establish a per-purchase break-even curve.
- To claim source CE ROI, require original native UI traces with pre/post
  purchase snapshots and an equally grounded no-purchase comparator, byte hash
  verification and the same clock/event phase. Never infer these from
  end-of-run Money alone.
