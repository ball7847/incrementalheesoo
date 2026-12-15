# 2026-12-15 — two-sided multi-policy goal-time design

The existing `design-robust` tests whether actions reach their goals **no later**
than the given deadline. This is insufficient when an incremental game's
intended pacing must not become *too fast* either.

The new `design-target-windows` searches a bounded 2-3-parameter grid
under 2-4 named policies for **every goal** inside a two-sided target window.

```sh
python -m balance design-target-windows \
  balance/examples/target-window-economy.json \
  balance/examples/target-window-policies.json \
  --vary /currencies/coins/rate=1:3:3 \
  --vary /milestones/first/threshold=4:6:2 \
  --relative-tolerance 0 --verify-half-step \
  --best-config /tmp/pacing-candidate.json
```

For target `T` and relative tolerance `e`, both endpoints are included:
`T * (1-e) <= observed <= T * (1+e)`.
A missing goal is `null` and fails the window. Examples:
`T=30 minutes` and `e=0.1` allows 27-33 game minutes.
The engine time unit remains **game seconds**, not real player minutes.

Each parameter combination is replayed under every declared policy, using
the same base economy and deterministic clock; optional half-step tests
repeat every policy with a finer model tick. The winning qualified design
must meet all windows across all policies (including half step if requested).
Infeasible candidates remain visible as evidence rather than silently
changing targets. Only a **qualified** candidate can be exported with
`--best-config`; no auto-approval occurs.

Existing `design-grid`, `design-robust`, `policy-portfolio`, and
`investment-recovery` remain unchanged. Nth prestige or cycle goals are
accepted through the existing `goal_events` contract. Searches are limited
to 36 numeric candidates, 4 policies and 240,000 estimated sampled ticks.

All economic inputs are user-authored; no CE, Shark, TPT, DD, IMR or AD game
original is being recalibrated or certified by this command.
No continuous-time optimum, global policy optimality, E4/M3 promotion or
automatic balance eligibility is asserted.
