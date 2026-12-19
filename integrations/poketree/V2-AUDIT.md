# PokeTree v2 source audit — read-only, manual (2026-12-19)

## Verified execution (2026-12-19)

- [Actions run #50488307667](https://github.com/ball7847/incrementalheesoo/actions/runs/50488307667) successfully executed the original JS audit and Python v2 replay against game SHA `7cf3ef7eb59f484c6902c8f51319ec3fd69faff2`.
- Actual log shows `POKETREE_V2_JS_EXIT=0`, `POKETREE_V2_PY_EXIT=0`, JS audit `costs=60, productions=8, influences=4, species=41`, and Python bounded verification `1,243 checks PASS`.
- Three synthetic strategies (`idle`, `tree-first`, `balanced`) were run for **360 seconds each** with a fixed 0.25 draw; checkpoints every 30s compared purchase levels, species counts, LP, type energies, accumulated influence and arrival timer.
- The temporary diagnostic push trigger was **removed** after this successful run. The v2 audit workflow is back to `workflow_dispatch` only with real failing exit codes. The obsolete v1 auto-sync remains paused.

## Status and purpose

The original `poketree-snapshot-v1` and its Python economic simulator have **not** been rewritten or certified against the current browser game. The legacy source synchronization was disabled after eight repeated scheduled `GAME LOGIC DRIFT` failures. Do not relabel legacy v1 output as current balance evidence.

Current, independently auditable modules:

- `audit-current-v2.mjs`: imports the **real current PokeTree game** JavaScript modules, checks user-approved invariants, and produces a source-SHA-pinned audit JSON with per-file SHA-256 hashes.
- `validate-v2.py`: independently recomputes bounded prices, energy gates, LP/LL/SL production, influence integration, five Pokémon-effect profiles, eligibility, type-energy production, radius and influx weights from that JSON.
- `.github/workflows/poketree-v2-audit.yml`: **manual-only** read-only audit; checks out latest game `main`, installs dependencies and uploads the report. It performs no push, pull request, game deployment or automatic merge.

### Covered in v2 bounded audit

- Save v6 and initial 10 LP, TL0 production/influence zero, TL1 first purchase.
- Four upgrade levels, TL0→1 10 LP, TL1→2 17 LP, TL≥2 ×3.5 shifted; LL linear + ×1.4, root and stem costs, LL11+ grass and TL/RL20+ energy gates.
- TL base production, LL additive +12%p, SL exponent +0.05 per SL.
- TL2 / RL10 / SL20 unlock boundaries.
- Meter-based influence integration and v6 radius/speed with Pokémon effects.
- The current 41-species roster, its effects dictionary and five synthetic cross-engine profiles checking condition logic (`anyOf`, `pokemonZero`, required counts, radius meter thresholds), Pokémon production boosts and type-energy modifiers.

### Not yet certified: blocks scheduled reactivation

1. Promote the new **bounded** Python v2 replay (`v2_replay.py`) into a general-purpose, verified long-horizon simulator, with save/milestone/higher magnitude tests. Existing legacy v1 simulator remains unchanged; do **not** just change fingerprints.
2. Extend the now-passing 3×360s tick/buy/arrival cross-engine replay to additional duration, source-controlled milestones (TL10/RL10), effect stacks, automation and varied random draws. Current 360-second coverage is not full-game parity.
3. Verify save v6 roundtrip, legacy migration and background timing limitations as applicable.
4. Validate independent engine parity with multiple actual source-driven traces (not simply fixture snapshots) and representative early and mid-game states.
5. Review any change in source hash or unsupported logic; keep fail-closed and PR review before applying changes. Only **after** these tests pass may the scheduler and PR proposal mechanism be re-enabled.

## Run

In GitHub Actions, select **PokeTree v2 source audit (manual; no sync)**, then **Run workflow**. Its artifact includes a machine-readable source snapshot; it is not an approved Python simulator input until the full parity gate is implemented.

Local command example (research and game checkout in sibling directories; game dependencies installed):

```bash
node research/integrations/poketree/audit-current-v2.mjs game /tmp/source-v2.json "$(git -C game rev-parse HEAD)"
python research/integrations/poketree/validate-v2.py /tmp/source-v2.json
```

The above does not require or modify any PokeTree save file. If it fails, inspect errors and fix the model contract; **never** suppress drift via a new baseline hash alone.
