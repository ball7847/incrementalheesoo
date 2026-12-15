# 범용 전체 성장구조 설계 도구 — 목표 아키텍처와 모듈 구현 계약
> **2026-12-15 설계 청사진.** 이 문서의 상자/객체는 **목표 구조**다. 현재 저장소에 없는 기능을 구현 완료로 간주하지 않는다. [기준 목표](whole-game-growth-design-objectives.md) · [구현 순서](../ROADMAP.md).

## 1. 데이터 및 실행 흐름

```mermaid
flowchart TD
  A["6개 실제 게임 소스·배포·저장·실측 자료"] --> B["마이닝: 공식·효과·해금·자동화·레이어·초기화·마일스톤"]
  B --> C["출처/버전/정밀도/증거 게이트"]
  C --> D["범용 시스템 모델 + 미지원 규칙 목록"]
  U["사용자 새 게임 기획·원본 경제·목표시간·정책"] --> D
  D --> E["상태 전이 엔진"]
  E --> F["정확 이벤트 기반 장기 시뮬레이터"]
  E --> G["세부 틱/정밀 기준 계산기"]
  F --> H["다정책·다목표 성장 분석"]
  G --> J["동등성·오차·안전성 비교"]
  F --> J
  H --> K["A 기존값 / B 신규 콘텐츠 / C 혼합 후보 탐색"]
  K --> E
  K --> L["추천 시각/조건·가격·효과·리셋/보존·마일스톤·부작용"]
  J --> L
  L --> M["승인용 설계 보고서·타임라인·경제 JSON"]
```

**두 갈래를 분리:** (1) 실제 게임 원본의 규칙·경계·부분 대표 이벤트 검증, (2) 사용자 정의 경제를 고속 계산하여 새 수치/콘텐츠를 제안하는 설계 엔진. (2)가 성공해도 (1)의 원본 전체 동등성 인증을 의미하지 않는다.

## 2. 엔진 계층 분리

| 계층/인터페이스(제안) | 책임 | 완료 전제 및 핵심 테스트 |
|---|---|---|
| SourceAdapter / Provenance | CE/TPT/DD/Shark/IMR/AD 공식·코드 위치·버전·SHA·지원/미지원 | 원본 인벤토리/계약 불일치 fail-closed |
| ModelIR / Schema | 재화, 생산기, Upgrade, Automation, Layer, Reset, Milestone, Unlock/Goal 구조 | 분기/순서/조건부 효과·모든 참조 유효성 및 버전 이관 |
| State / Transition | 금액/재화·레벨·해금·자동화 상태·리셋 후 보존·진행·오프라인 | 무결성·선행 조건·이벤트 순서·비유한/초대형 수치 |
| EventScheduler | 다음 구매/해금·자동화 발동·마일스톤·리셋·레이어 전환을 이벤트 후보로 탐색 | 중간 선행 이벤트를 건너뛰지 않는 상·하한 또는 안전 계약 |
| ExactIntervalSolver | 일정·정확 적분 가능한 생산 경로 점프 | 레퍼런스 틱 결과/이벤트 순서 비교 및 경계 검증 |
| FineTickFallback | 복잡한 동적 공식/캐시/숫자/시간 의존 구간을 세밀히 계산 | 성능 예산·오차 상한/미지원 감지·의미 없는 강제 단순화 금지 |
| PolicyRunner / TimePolicy | 즉시·저축·효율·방치·오프라인/세션, 자동구매 우선순위 | 동일 상태에서 정책 교체 시 결과와 검열의 정합성 |
| Metrics / Analyzer | 레이어별 주기, 강화 기여, 정체·회복, 조작량, 엔딩 시간 | 게임시간·현실시간/활성시간 분리, 미관측 null |
| ContentProposer | 기존 수치·신규 생산기/업그레이드/자동화/레이어/마일스톤·환생 후보 | 수치/조건/시각/대상/보존 전부 기술된 가상 경제 결과 |
| MultiGoalOptimizer | 다정책 목표 양방향 시간창, Pareto, 후보 최적화, ablation | 실제 시험한 후보 내 결과/불확실성, 전역 최적성 허위 주장 금지 |
| Reporter / UI | 경제/레이어 그래프, 타임라인, 변경 전후, 인계/승인 | 근거 수준·가정·미지원·사용자 승인 명시 |

## 3. 공통 모델 상태·이벤트 계약

아래는 **앞으로 단계별로 구현할 논리 스키마**이며, 현재 `balance/model.py`에 아래 필드가 모두 구현되어 있다는 뜻이 아니다.

```text
GameModel
  id, version, source_provenance, numeric_engine, clocks, rules
  currencies[]: initial, cap, generation, reset_behavior
  producers[]: costs, production, scaling, unlock, level, layer
  upgrades[]: target, type, strength, price, duration, stacking, persistence
  automations[]: unlock, price, activate, trigger, frequency, priority, targets,
                  offline_allowed, reset_behavior
  layers[]: currency_ids, prerequisites, gate, progression, reset_ids, milestones
  resets[]: trigger, reward, reset_scope, retention_rules, cascade, cooldown
  milestones[]: predicate, sticky, reward/effect, permanence, layer
  goals[]: event_type, scope, target_time, tolerance, clock_type, policy
  policies[]: purchase, save, automate, reset, online/offline/active sessions

GameState
  time_game, time_wall?, time_active?, balances, lifetime_earned?
  producer_levels, purchased_upgrades, unlocked, achieved_milestones
  layer_progress, reset_counts, automation_enabled, auto_cooldown
  last_transition, cached_effects?, provenance_of_comparison

Events
  CurrencyThresholdCrossed, PurchaseAffordable, PurchaseExecuted
  ContentUnlocked, AutomationPurchased, AutomationActivated/Triggered
  MilestoneReached, LayerUnlocked, LayerCompleted
  ResetEligible, ResetExecuted, ResetRewardGranted, OfflineResume
```

**이벤트 기록은 최소/압축형**이어야 한다. 장기 플레이의 모든 UI 틱과 사소한 구매를 실험마다 전부 남기는 것은 기본 요구가 아니다. 중요한 경제 상태는 체크포인트 요약과 필요한 이벤트로 재구성한다.

### 리셋 전이 불변조건

1. 초기화 직전 이벤트 상태에서 **보상 계산**을 실행한다(원본 순서에 맞는 레이어 예외 처리).
2. `reset_scope`의 재화·생산기·업그레이드·자동화 상태를 초기화한다.
3. `retention_rules`의 영구/조건부 유지·마일스톤/상위 레이어 보존을 원본 조건에 따라 적용한다.
4. `cascade`로 하위 레이어를 재설정할 때 계층 순서와 중복 보상 금지를 보장한다.
5. 리셋 후 신규 해금/구매/자동화 자격을 다시 계산한다.
6. 위 단계는 **게임별 원본 이벤트 순서에 맞추어 변형 가능**하며, 단일 고정 순서가 모든 게임에 적용된다고 주장하지 않는다.

### 해금·자동화 상태 기계

```text
LOCKED --predicate true--> UNLOCKED
UNLOCKED --free unlock or paid purchase--> OWNED
OWNED --toggle/prerequisite/time--> ACTIVE
ACTIVE --trigger & cooldown & policy--> EFFECT_EXECUTED
ACTIVE --disabled or reset (when not retained)--> OWNED/UNLOCKED/LOCKED
```

사용자 보고서의 **unlock / purchase / activation / effect** 네 시각을 분리한다. 마일스톤 보상의 자동화 언락/영구 상태와 초기화 후 자동화 유지 여부를 같은 조건 엔진에 연결한다.

## 4. 이벤트 기반 가속의 안전성

**단계별 성능 구현:**

1. `rate`가 상수인 기간의 정확한 비용 도달시각 계산(현재 보유량, 생산율, 가격, 이벤트 순서, 틱의 경계 반영).
2. 지정된 행동 정책이 임계점 사이에서 상태를 바꾸지 않는다는 조건 확인.
3. `softcap`·보유량 종속 생산·자동화 틱·일시 효과·다중 재화가 있으면 가능한 해석적 사건 계산만 허용, 그렇지 않으면 세부 틱 사용.
4. 로그가 필요한 체크포인트는 이벤트로 예약하되 **체크포인트 관측 행위를 경제 상태 변화와 혼동하지 않는다**.
5. 기준 세부 틱 대비 각 선택 시점 `balances/rates/actions/achievements/resets`와 사건 순서의 정확·허용 오차 확인 후 안전 경로 승인. 안전할 수 없는 구성은 `unsupported_fast_path`로 정직하게 거부/폴백.
6. 수일~수주 게임시간, 10~100+ 연계 요소 등 **측정 가능한 벤치마크**에서 CPU 시간, 이벤트 처리량, 메모리, 정확도 보고. 가속 배수를 측정하지 않았다면 추측하지 않는다.

**반례 테스트:** 구매 임계 1틱 앞/뒤; 무료 구매/수입0/잔액 캡; 환생 후 자원 복구; 구매/환생이 같은 틱에 동시 도달; 자동구매 쿨다운과 레이어 해금 충돌; 오프라인 수익 상한; 큰수 precision/rounding; 중첩 소프트캡; 마일스톤 영구화/리셋 후 재발동; 여러 정책과 지연 구매.

## 5. 설계 후보/목표/정책 아키텍처

```text
Inputs: GameModel + Goals + PlayerPolicySet + SearchBudget
Candidate:
  previous_value_changes[]
  new_content[]  # producer/upgrade/automation/layer/reset/milestone
    - unlock_rule, expected_unlock_time_by_policy
    - purchase_cost, expected_purchase_time_by_policy
    - activation_rule, expected_activation_time_by_policy
    - effect_type, effect_formula, effect_target
    - persistence, retention/reset, prerequisites
Outputs:
  baseline_by_policy
  proposals_A_existing_only
  proposals_B_new_content_only
  proposals_C_hybrid
  milestones/layers/resets/timeline_by_policy
  goal_error_windows + manual_action_burden + dead_content
  ablation_effect_for_each_new_content
  provenance + unknowns + tested_only_optimality
  qualified? -> executable hypothetical economy, else null
```

### 콘텐츠 해금 시각을 추천하는 방법

- 시간 자체에 해금을 매다는 대신 **재화·총 획득량·생산기/업그레이드 보유·마일스톤·환생 횟수·레이어 상태·복합 조건**을 원본 게임 마이닝에서 유형별로 수집한다.
- 후보 조건 → 정책별 실제 달성시각 → 구매 가능/구매시각 → 자동화 실행/레이어 전환/환생 시각을 동시에 재시뮬레이션한다.
- 후보가 무효/사장되는 경우, 예컨대 자동 구매가 더 이상 필요 없는 후기 단계에 처음 활성화되는 경우, 가치가 없는 후보로 표시한다.
- 목표시각만 잘 맞췄다는 이유로 모든 정책에 좋다고 평가하지 않는다. **새 레이어가 너무 일찍 열려 하위 콘텐츠가 건너뛰어지는지**, 신규 자동화가 이미 수동 반복이 끝난 뒤에 해금되는지, 보상/리셋이 기존 강화의 효용을 제거하는지 확인한다.

## 6. 증거 레일·현재 코드의 실제 위치

- 현재 기존 모듈: `balance/model.py`, `balance/engine.py`, `balance/upgrade_recommend.py`, `balance/two_upgrade_portfolio.py`, `balance/large_optimizer.py`, `balance/ce_original_bridge.py`, `balance/six_native_coverage.py`. 이들은 현재 **부분 경제/수치/제한 콘텐츠 후보**로 평가하며 위 목표 아키텍처를 모두 구현한 것은 아니다.
- 원본 6게임의 `games/*/records.json` 247개, 내부 링크 170개는 **근거 있는 소스 레코드와 관계**이며 전체 실행 가능한 경제 요소 수와 다르다.
- 원본 일부 구간 E4/M3 인증 2개, 전체 원본 게임 인증 0, 엄격 자동 밸런스 적격 0 유지. 플레이어 실제 28일 기록을 가상 시뮬레이션의 입력 목표나 원본 수치로 자동 대체하지 않는다.
- 기존 [2026-12-11 성장 구간 마이닝 가이드](growth-model-first-mining.md)의 E/M·출처/정밀도/검증 규칙은 유지하되 **전체 구매 시각 수집·개별 구간 인증 중심의 개발 우선순위는 최신 계약으로 대체**한다.
