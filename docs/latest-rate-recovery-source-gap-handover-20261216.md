# 2026-12-16 신규 개발 인수인계 — 환생 후 생산률 복구와 원본 근거 공백

저장소: `ball7847/incrementalheesoo`. 이 페이지는 작업 연결점이며 GitHub PR의 실제 상태, 최신 HEAD/CI, 마지막 main CI는 새 대화에서 재조회한다. 기존 `AGENTS.md`, `docs/whole-game-growth-design-objectives.md` 우선.

## 이번 구현과 엄격한 의존 순서

1. [PR #283](https://github.com/ball7847/incrementalheesoo/pull/283) — `balance/reset_production_rate_recovery.py`. 합성 환생 직전 유효 명목 초당 생산률(생산기·배율·소프트캡·마일스톤 포함)과 후속 *실제 평가된 틱*의 생산률을 비교한다. 첫 복구 합성 게임초, 다음 리셋/시뮬레이션 종료 검열, 기준 생산률 0의 비교 불필요 처리를 각각 구분. 동일 유효 생산률 계산을 실제 런타임과 공유한다. 정책 보고서·CLI·고정/가속 동등성 검증에 연결. 하드캡에 의해 실제 적립된 순생산률과는 다른 측정임.
2. [PR #284](https://github.com/ball7847/incrementalheesoo/pull/284) — `balance/reset_rate_policy_audit.py`. 자동화/수동 정책 차이를 포함해 후보·정책·환생번호·재화별 복구 시점과 검열 상태를 CLI/로컬 UI에서 비교한다. 복구/미복구 정책을 구분하는 예제. 실행 불가능 정책은 `policy_unavailable`; 기본안은 이 후보 전용 요약에 포함되지 않음.
3. [PR #285](https://github.com/ball7847/incrementalheesoo/pull/285) — `balance/source_evidence_gap_inventory.py`. SHA 고정 기존 3종 원본 검증기(대표 체크포인트 22, 자동화 소스 규칙 33, 원본 초기화 전후 11)를 매번 재실행한 뒤 **6게임별 근거와 미확보 영역**을 표시한다. 원본 시간축 비교/변환 없음, 자동화 첫 실행 시각 인증 없음. Shark Chromium 첫 Prestige DOM 1건과 나머지 주입 원본 상태를 분리.
4. [PR #286](https://github.com/ball7847/incrementalheesoo/pull/286) — 최신 HANDOVER/TASKS/PROGRESS/ROADMAP 연결 및 다음 원본 마이닝 순서 정리.

병합 순서: #283 → #284 → #285 → #286. 매 PR 최신 커밋 기준 Actions **10/10 성공**, mergeable 확인 후 순서대로 병합한다. 마지막 `main` CI는 별도로 확인한다.

## 재현

```bash
python -m unittest discover -s tests -v
python -m unittest discover -s tests -p 'test_reset_production_rate_recovery.py' -v
python -m unittest discover -s tests -p 'test_reset_rate_policy_audit.py' -v
python -m unittest discover -s tests -p 'test_source_evidence_gap_inventory.py' -v
python -m balance.reset_rate_policy_audit balance/examples/reset-rate-policy-audit.json
python -m balance.source_evidence_gap_inventory
python -m balance.full_horizon_parity_audit balance/examples/full-horizon-weeklong-parity.json
python -m balance.structural_web_app --port 8766
node --check web/structural-workbench/app.js
```

## 다음 원본 마이닝 (추측 배제)

- **Shark**: 이미 원본 DOM 첫 Prestige 전후 1건과 자동화 **규칙/간격** 자료가 있으나, 두 범주를 한 실제 플레이 정책의 *첫 자동화 해금→구매→활성→구매 실행* 시계로 연결하지 않았다. 원본 SHA/정확한 정책·기준 tick·관측 종료/미발생을 명시하고 대표 구간만 동결할 것. 실제 사용자 1회차 엔딩 28일은 비최적 현실 경과이며 원본 게임초나 구매시각으로 보정하지 않는다.
- **DodecaDragons**: source `script.js`의 저장소/실제 배포 SHA 불일치가 해결되지 않았으므로 공식 운영판 완전 인증 금지. 새 자동화/해금 관측 이전에 실제 배포본의 식별/시계와 저장소 소스를 대조.
- **Calculator Evolution**: Quantum 자동화 tick/phase 소스 규칙은 원본 초가 아니다. 실제 플레이 상태에서 자동화 최초 실행을 직접 관측하기 전 초 단위 최초 시각 생성 금지.
- **TPT/IMR/AD**: 현재 3종 원본 근거 카탈로그 안에는 해당 게임의 자동화 실행 단계 규칙 또는 첫 실행 시각이 없다. 게임에 자동화가 없다는 결론 금지. TPT/AD 초기화 자료는 주입 원본 상태 중심이며, IMR Rank 경계 자료는 복수 tick의 동일 순간 리셋 전후 검증을 대체하지 않는다.
- **전체 게임**: 해금, 신규 레이어, 반복 환생, 보존, 마일스톤 및 원본 자동화 실제 발생의 중요 체크포인트만 수집하고 모든 구매시각의 전수 기록은 하지 않는다. 원본 첫 엔딩/후반 전 구간 적격 자동밸런스 판정은 보류.

**계속 유지할 제한:** 원본 6게임 전체 동등성 인증 0, 엄격 자동밸런스 적격 0, 사용자 승인 전 게임 규칙 자동 변경 0. 합성 모델 정합성과 원본 게임 시간/행동 동등성은 별개.

## 후속 PR #287 — Shark 자동화 원본 주입 상태 4단계 검증

[PR #287](https://github.com/ball7847/incrementalheesoo/pull/287)에서 실제 DOM 첫 Prestige(feature1/Shard1)와 원본 Shark 자동화 `unl`/구매/토글/자동 실행 함수의 주입 상태 경계를 SHA 고정 VM에서 대조한다. `node games/shark/original-first-automation-stage-gates.cjs`를 Shark CI에 추가. feature2 및 1000 Shard는 **별도 주입**이므로 정상 플레이 첫 해금·활성·실행 시각을 산출하지 않는다. 반드시 #283→#284→#285→#286→#287 순서 CI 성공 후 병합.
