# CE source-scoped investment decisions vs new-game payback tool — 2026-12-15

## Measured/derived scope

Pinned original CE 1.1.37 CPU/Base shop policies: five fresh Chromium
UI trajectories, 33 ms original loop, simulated 239.976 game seconds.
Native terminal Money and Money/s and first purchase milliseconds agree
with the source partial VM. Source evidence:
`growth-models/ce-original-five-shop-policy-evidence-20261215.json`;
partial shop pre/post snapshots:
`games/ce/cpu-base-purchase-order-samples.json`.

| Policy | Final native Money | Final Money/s | Money vs no-buy | Rate vs no-buy |
|---|---:|---:|---:|---:|
| CPU then Base | 0.4326745 | 0.0042 | +0.1813234 | +0.0021 |
| Base then CPU | 0.4026676 | 0.0042 | +0.1513165 | +0.0021 |
| CPU only | 0.4626745 | 0.0042 | +0.2113234 | +0.0021 |
| Base only | 0.2213511 | 0.0021 | -0.0300000 | 0 |
| No purchase | 0.2513511 | 0.0021 | 0 | 0 |

The source partial VM records CPU initial Money spending 0.02 and Base
initial Money spending 0.03, obtained from actual recorded before-minus-after
liquid Money in shopBuy events. The terminal native UI observations independently
agree with the VM, **but the native Chromium's individual purchase cash-flow
snapshots were not independently verified in this derivative**.

These are **terminal outcomes for five specified policies**, not global
optimality. CPU-only has greater terminal Money than both two-purchase
policies at this horizon; this does not demonstrate Base is universally
suboptimal over longer horizons or under a different policy.

## Reproduction

```sh
python growth-models/ce_investment_decision_summary.py --check
python -m unittest discover -s tests -p test_ce_investment_decision_summary.py -v
python -m balance investment-recovery \
  balance/examples/investment-recovery-economy.json \
  balance/examples/investment-recovery-policies.json \
  --action machine --currency coins
```

The last command is a **synthetic new-game economy**, not a CE source model.
CE source-scope purchase cost observations and policy end points cannot by
themselves fix a time-resolved native ROI crossing or establish its
counterfactual causality. Next source action: SHA-check complete native CE
JSON artifacts and compare same-clock Money curves and individual shop events
between matched investment/no-buy runs, acknowledging differences in
programme state and policy if present.

Original M3 certification count remains 2 independent scoped segments and
strict automatic-balance eligibility remains 0.
