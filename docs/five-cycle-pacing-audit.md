# Five-reset synthetic pacing audit

This provides an **integrated next step toward a growth-structure design
tool**, not another mined source-game fragment.

```sh
python -m balance cycle-pacing \
  balance/examples/five-cycle-economy.json \
  balance/examples/five-cycle-policies.json \
  --prestige ascend --currency coins --count 5 --fast-ratio 0.67 --slow-ratio 1.5
```

The synthetic example has base coins/s = 1, reset threshold 10 coins,
one shard per exactly-threshold reset, and each retained shard multiplies
coins/s by `1 + 0.5 * shards`. A priority automated reset policy and
a manual 2-game-second policy are compared with a no-reset baseline.
The only actual simulated events, not extrapolations, are included.

Fields:
- First interval = game initial state to first reset.
- Each later interval = difference between consecutive actual Prestige events.
- Duration ratio comparison begins at the **third reset**, comparing second
  to third reset intervals. The first interval is never treated as an
  equivalent post-reset cycle.
- A low consecutive interval ratio flags acceleration; a high one flags
  a slowdown. Thresholds are caller-supplied diagnostics, not validated
  indicators of poor game design. No false positive from the initial interval.
- Incomplete paths use `censored_from_occurrence` and preserve the
  observation horizon; they are not inferred as infinite or zero time.
- Balances and rates sampled at reset times are **post-action/pre-production**.
  These are reset aftermath values, not pre-reset instantaneous rates.

The CLI supports 3-5 resets, 2-4 policies, <=120000 sampled ticks.
This model's continued resource growth is intentionally simplistic and is
not a claim about player experience or original-game time-to-prestige.

Use `design-target-windows` and goal labels `prestige:ascend#N` and
`cycle:ascend#N` to fit specified event times; use `cycle-pacing` to
inspect actual sampled reset intervals, post-reset rates and changes across
policies. Direct automatic optimization of five-cycle experience is not
certified; the two commands do not share a source-game equivalence claim.

All source confidence / release gates unchanged:
`original_runtime_verified=false`, `automatic_balance_ready=false`.
