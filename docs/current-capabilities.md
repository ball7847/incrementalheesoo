# Current capability index — 2026-12-16

## PokeTree independent integration (2026-12-16)

- **자동 소스 데이터 동기화 구현:** 게임 `main`을 약 6시간 주기로 조회, 변경된 지원 데이터 추출 및 의미적 변경 여부 판정, 원본 JS↔Python 체크포인트와 테스트 검증 성공 시 **연구 저장소 PR** 생성. PR 생성 권한/설정이 허용되어야 하며 자동 병합·새 알고리즘 해석·즉시 웹훅은 지원하지 않음. [워크플로](../.github/workflows/poketree-auto-sync.yml).

- [PokeTree research adapter](../integrations/poketree/README.md): pinned JSON data → early-game fixed-step simulation, 14 species, three level20 GP+type-energy gates, multiple deterministic purchase policies, seeded probabilistic capture cohorts, first unlock/capture and accounting diagnostics.
- Separate GitHub Actions cross-engine job compares **240 scoped checks** against the **actual pinned PokeTree game JavaScript**, including costs, influence, unlock criteria, type gates and individual transitions. This is **not full-game JS parity**; `source_game_verified=false` stays true for complete behavior.
- Real `ball7847/poketreeincremental` repository and GitHub Pages bundle are not modified. Snapshot updates require explicit game SHA review; source commit is pinned.
- [Reproducible cohort reports](../integrations/poketree/README.md) retain censoring/missing acquisitions; no TL10 time goal or automatic balancing approval.


Machine-readable source: [current-capabilities.json](current-capabilities.json). Run `python tools/check_capability_catalog.py` to detect missing referenced code, duplicate IDs and invalid classifications.

This is a **current implementation inventory**, not a product completion percentage. Status `implemented` means executable code exists, **not** verified original-game equivalence. `partial` states an executable subset exists. `research` records evidence without claiming an integrated reusable feature. `not_supported` records explicitly missing capabilities.

Do not sum source rows, tests, PR counts or synthetic periods into a completeness percentage. For source evidence consult `balance/source_evidence_gap_inventory.py`; its three catalogs are a subset of historical mining, not the complete evidence universe.

The source-native timeline adapter now derives only SHA-pinned same-policy intervals, and the relative pacing bridge uses exact dimensionless ratios without clock conversion. These are **partial evidence and comparison features**, not full-game source certification or human-time forecasts. See [source intervals](source-native-pacing-intervals-20261216.md) and [relative comparison limits](source-relative-pacing-bridge-20261216.md).

Original source mining now also separates [automation clock expressibility gaps](source-automation-compatibility-20261216.md) from [two explicitly curated same-event policy time contrasts](source-native-policy-contrasts-20261216.md). Clock syntax and policy event deltas are evidence only; neither confirms normal-play automatic operation or game-wide optimality.

Read this current index alongside `ROADMAP.md`. Keep historical work logs in `HANDOVER.md` rather than generating another competing live status table.

## Next repairs in dependency order

1. **Source evidence provenance:** add per-observation, SHA-anchored source and clock references; remove hard-coded aggregate claims when a proof-bearing registry exists. Preserve unknown outcomes.
2. **Post-reset credited output:** distinguish nominal pre-cap rate, accepted currency credit and spend/grants using the existing currency ledger. Do not infer production from balance delta alone.
3. **Long horizon verification:** continue using conservative event jumps. Prove interval eligibility, validate dynamic boundaries via dense fallback, report coverage and computation budgets. Never claim that sampling a few windows certifies the unobserved full horizon.
4. **Integrated design:** trace a verified rule through original source -> normalized schema -> generic engine -> proposed content -> goal-time comparison, without auto-approving user game changes.

Every repair must add regression tests and preserve existing API compatibility; keep `automatic_balance_ready=false` unless strict gates are independently satisfied.
