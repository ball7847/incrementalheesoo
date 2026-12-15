# Integrated user-economy growth-design candidate report — 2026-12-15

## Objective and CLI

Connect two existing verified *software mechanisms*, not two original
game certifications: finite 2–3 economic parameter inverse search and
3–5 consecutive Prestige event-cycle audit for the selected qualified design.

```sh
python -m balance design-report \
  balance/examples/five-cycle-economy.json \
  balance/examples/integrated-five-cycle-design.json \
  --verify-half-step --best-config /tmp/qualified-five-cycle.json \
  --output /tmp/growth-design-report.json
```

The input specification contains: `goals` (exact goal event/cycle labels
to desired game seconds), `policies` (2–4 bounded policy definitions),
`variations` (2–3 economic JSON Pointers to [low,high,samples]),
`relative_tolerance` (two-sided ratio, <=1), and `cycle_audit`
(prestige, currency, count 3–5, optional diagnostic fast/slow thresholds).

**Selection order:**
1. Evaluate finite parameter grid and all declared goal windows under all policies.
2. Optionally repeat target verification with a half-duration step.
3. Select the lowest-error candidate that passes **every** window, or return
   `no_qualified_candidate` with `selected_economy_parameters=null`.
4. Only for a qualified candidate, re-run its policy set and measure
   actual observed 3–5 Prestige events, reset intervals, post-action balances,
   production and diagnostic pacing flags.
5. Export a complete candidate economy ONLY if qualified. The separate JSON
   report is still produced without an export option.

**Not asserted:** a qualified candidate automatically achieves 5 resets under
every policy. Cycle audit explicitly records unobserved/censored resets;
`all_cycle_policies_observed_requested_resets` states whether every declared
policy observed all requested reset events. Goal-window qualification applies
only to the configured goals, not automatically to the fifth reset.

The search reserves its existing simulation work budget plus one candidate
cycle audit. No source-game original checkpoint, game-wide parity, real-human
playtime, global optimality or automatic balance approval follows from this
report. `original_runtime_verified=false` and
`automatic_balance_ready=false` are invariant.

The sample is an intentionally user-authored synthetic economy, not Shark,
CE, TPT, AD, DD or IMR. Its setup demonstrates how a designer can nominate
first/second/third reset times, search candidate values and inspect five-cycle
consequences without adding more source-game microtests.
