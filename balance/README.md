# 신규 증분형 게임 밸런스 도구

## 자동화 첫 실행·후속 성장 시간에 맞춘 주기 조정 (2026-12-16)

기존 생산률·레이어/환생 해금 문턱값 조정에 이어, `balance.goal_guided_automation_interval_tuning`은 **이미 등록된 자동화 하나의 실행 주기**만 바꿔 성장 목표를 비교한다. 자동화 대상·구매가격·해금 조건·기존 작업·기준 주기 외 내용은 유지한다. 사용자가 명시한 최대 12개 양수 주기를 합성 게임의 step에 맞게 검증한다.

예제는 ore 기본 생산률1/게임초, 드릴 구매1 ore, 자동화 구매1 ore·기준 주기1게임초, 필요 ore6 레이어를 사용한다. 목표는 첫 자동 드릴 구매 3게임초 및 레이어 해금 6게임초다. 제시한 주기 1/2/3 게임초 중 주기2는 두 목표에 적격인 후보로 제시된다. 실제 해금·획득·활성·첫 성공 실행의 관측도 정책별로 포함되며 미발생 시 null로 처리한다.

이 주기는 **가상 게임 엔진의 선언 주기**이며 Shark나 Calculator Evolution의 서로 다른 자동화 스케줄러 시계를 강제로 환산하거나 연결하지 않는다. 범용 구조 검증과 원본 자동화 동등성 검증을 분리하고, 사용자 게임 수치는 승인 없이 반영하지 않는다.

## 원본 정책 근거와 성장구조 후보의 상대 진행 비교 (2026-12-16)

`balance.source_anchored_design_portfolio`는 **SHA가 확인된 같은 정책의 원본 사건 두 개**와 별개로 선언한 합성 게임의 비교 목표 두 개를 연결한다. 기존 `structural_design_portfolio`의 후보들을 동일한 명시적 목표·행동 정책으로 검증한 뒤, 모델 내부의 두 사건 상대 간격 `(후속 시각 - 첫 시각) / 첫 시각`만 원본 근거의 상대 간격과 비교한다. 실제 원본 시각은 게임 설계 목표시간으로 복사하지 않는다.

고정 예제는 DD 첫 Dragon 165, Fire 해금 601의 비율 `436/165`을 사용한다. 다른 합성 게임의 첫·둘째 레이어 목표를 3, 10 게임초로 독립 선언한 경우, **합성 목표에 적격인 후보**와 **원본 근거의 상대 형태에 가장 가까운 후보**가 서로 다를 수 있다. 전자는 기존 포트폴리오의 적격 판정, 후자는 오직 참고 분석으로만 제공하고 추천·승인에 사용하지 않는다.

미관측 후보는 비율도 null이며, 조건에 맞지 않는 정책은 미적격으로 구분한다. 서로 다른 원본 정책·게임·시계 원점·횟수 관측을 합치지 않는다. 원본 6게임 전체 재현, 자동 패턴 역설계, 절대시간 변환, 현실 28일 플레이 인증은 제공하지 않는다.

## 다단계 성장 경로의 목표 해금 시점 동시 설계 (2026-12-16)

`balance.goal_guided_multistage_tuning`은 하나의 선언된 합성 성장구조와 정책들에 대해 **두세 개의 서로 다른 기존 해금 조건**을 동시에 변경한다. 선택적으로 기존 재화/행동의 생산률 한 개를 함께 변경할 수 있다. 각 문턱값 후보와 생산률 배율은 사용자가 지정한 양수 값만 사용하며, 조합 수는 **최대 12개**로 한정한다. 조건은 각 레이어·마일스톤·자동화·환생의 기존 `currency_at_least` 목록에서 선택하고, 두 축이 동일한 정의를 중복 수정하는 경우는 거부한다.

예제는 ore 생산률 1/게임초, 레이어 1·2·3 필요량 10·20·30에서 시작하여 **3·8·15 게임초**에 각각 해금하려는 목표를 선언한다. 배율 [1,2]와 첫 두 레이어 필요량 [6,10], [16,20]을 모두 함께 계산한다. 그중 생산률 2, 첫 레이어 필요량 6, 둘째 레이어 필요량 16은 기존 셋째 레이어 필요량 30을 그대로 두고 세 목표를 만족한다.

평가 결과는 기본 구조를 포함해 후보별 관측된 목표 수·실제 관측 시각·해당 시간 목표 적격 여부·최소 변경 적격 후보를 명확히 구분한다. 실현 불가능한 시각을 추정하지 않고 관측 안 된 단계는 검열한다. 이 합성 결과로 원본 게임 전체 성장 구조 또는 인간 실제 플레이 시간을 검증했다고 주장하지 않는다.


## 단일 목표 요청에서 성장구조 설계안 통합 비교 (2026-12-16)

기존의 생산률·해금 문턱값 개별 탐색 및 둘의 조합 탐색을 **하나의 동일한 포트폴리오**로 묶어 평가하는 `balance.goal_guided_design_brief`를 추가했다. `portfolio`에 기반 합성 경제·레이어·자동화·환생 구조와 정책·목표시간을 선언하고, `tuning`에 선택적 `rate`, `gate`, `include_joint` 조정 범위를 전달한다. 후보 목록을 손으로 작성할 필요는 없다. 사용자가 말로 성장 목표를 지시하면 분석 담당자가 내부적으로 이 명시적 시나리오를 작성·검증하는 용도다.

동일한 정책·목표·시간축에서 **기본 구조 / 생산률만 변경 / 해금 조건만 변경 / 두 가지 동시 변경** 후보를 평가한다. 생성 후보는 최대 12개이며 전체 평가 횟수와 계산 예산은 기존 포트폴리오 제한을 그대로 적용한다. 선택한 조건은 기존 `currency_at_least`에 한정하며, 근거 없는 원본 게임 규칙을 생성하지 않는다.

결과에서 `recommended_id`는 *모든 선언된 목표시간 허용오차를 만족하는 적격 후보* 중 기존 포트폴리오의 Pareto 선택이고, `least_edited_qualified_id`는 적격 후보 중 수정 대상 수가 적은 대안이며, `closest_fully_observed_id`는 참고용 근접 후보(미적격일 수도 있음)다. 미관측 이벤트는 `right_censored`, 목표 대비 선행·지연은 `too_early`·`too_late`, 목표 만족은 `within_target`으로 구분한다.

예제에서는 첫 레이어를 3게임초, 두 번째를 10게임초에 해금하려는 목표를 만족시키기 위해 ore 생산률 2배와 첫 레이어 필요량 6을 **동시에** 적용하는 합성 후보만 적격 처리된다. 이는 원본 게임 마이닝 동등성, 현실 시간 예측, 사용자 게임 반영, 사용자 승인 또는 전역 최적화가 아니다.


## 다중 목표 생산률·해금 문턱값 동시 조정 (합성 게임, 2026-12-16)

`python -m balance.goal_guided_joint_tuning balance/examples/goal-guided-joint-tuning.json`

동일한 방식의 **28일 합성 시나리오**는 `python -m balance.goal_guided_joint_tuning balance/examples/goal-guided-joint-multiweek.json`에서 검증한다. 이 예제는 생산률 2배와 첫 레이어 필요 ore 345,600 조합으로 첫 레이어 172,800 게임초(2일), 두 번째 레이어 604,800 게임초(7일)을 목표로 삼는다. 28일은 합성 게임 시간 지평으로, 상어 증분게임을 28일 플레이한 현실 시간과 대응시키지 않는다.

하나의 기존 생산률과 하나의 기존 레이어·마일스톤·자동화·환생 `currency_at_least` 해금 조건을 **동시에** 변경하는 후보를 탐색한다. `rate.target`은 기존 통화 생산률 또는 액션의 생산률이며 `rate.multipliers`로 후보 배율을 지정한다. `gate.target`은 기존 `{"group":"layers","id":"first_layer","condition_index":0}`와 같은 선행조건이며 `gate.thresholds`로 문턱값을 지정한다. 두 축의 카르테시안 곱이 최대 12개여야 한다.

예제의 경제는 ore 1/게임초, 첫 레이어 해금 ore 10, 두 번째 레이어 해금 ore 20이다. **첫 레이어 3게임초·두 번째 레이어 10게임초**를 동시에 만족시키려면, 지정된 후보 범위에서 ore 생산률 2배와 첫 레이어 필요량 6을 조합할 수 있다. 단일 변경으로는 두 목표를 동시에 만족시키지 못한다. 기존 다중 정책·목표 허용오차·시간 순서와 재화 잔액은 동일 엔진에서 함께 계산한다.

`recommended_id`는 선언된 모든 정책·목표를 충족하는 적격 후보만 나타낸다. 목표가 관측되지 않으면 그 시각은 null로 남기며, 미적격 후보를 적격으로 표시하지 않는다. **원본 게임 재현, 자동 콘텐츠 생성, 인간 현실시간 예측, 사용자 게임 변경 또는 승인에는 해당하지 않는다.**


## 목표시간 기반 기존 해금·환생 문턱값 조정 (합성 게임, 2026-12-16)

`python -m balance.goal_guided_gate_tuning balance/examples/goal-guided-gate-tuning.json`

기존 마일스톤·레이어·자동화·환생의 선언된 `requires` 중 하나의 **currency_at_least** 조건을 선택하고, 사용자가 지정한 최대 12개 문턱값을 성장구조 시뮬레이션으로 비교한다. 다른 AND 조건, 정책, 공식, 원본 게임 데이터는 변경하지 않는다.

- `tuning.gate`: `{"group":"layers","id":"second_layer","condition_index":0}`. 기존 구조에 존재하고, 선택한 조건이 `currency_at_least`여야 한다.
- `tuning.thresholds`: 서로 다른 양수 재화 문턱값 목록. 이미 존재하는 기존 문턱값은 baseline으로만 평가한다.
- `portfolio`: `scenario`, `policies`, `goals`, `terminal_currency` 및 선택적 가속/평가 예산. 사전 작성된 후보는 받지 않는다.

예제는 ore 10에서 처음 해금되는 2번째 레이어를 5게임초에 해금하는 목표에 대해, **사용자가 지정한** 후보 5·8·10·15를 비교한다. ore 생산률은 1/게임초 그대로이며, 필요량 5로 변경한 가상 후보가 목표시간에 맞는다.

모든 목표 허용오차를 만족하지 못하면 `recommended_id=null`로 처리한다. 별도 `closest_fully_observed_id`는 미적격 대안일 뿐 채택 추천이 아니다. **실제 게임, 원본 마이닝, 사람의 현실 28일 시간표를 변경·재현하지 않는다.**


## 목표시간 기반 생산률 후보 자동 생성 (합성 게임, 2026-12-16)

`python -m balance.goal_guided_rate_tuning balance/examples/goal-guided-rate-tuning.json`으로 기존 생산률 하나를 지정한 배율 후보로 바꿔가며 **모든 선언된 정책·목표시간**을 기존 성장 구조 엔진으로 평가한다. 로컬 UI에서는 **목표시간 기반 생산률 자동 조정**을 선택한다.

입력 JSON:
- `portfolio`: 기존 `structural_design_portfolio` 입력에서 `candidates`와 `ablate`를 제외한 `scenario`, `policies`, `goals`, `terminal_currency` 및 선택적 `accelerated`, `max_evaluations_per_run`.
- `tuning.target`: `{"kind":"currency_rate","id":"ore"}` 또는 `{"kind":"action_production","id":"miner","currency":"ore"}`.
- `tuning.multipliers`: 1~12개의 **사용자가 지정한** 양수 배율. 1배는 원래 baseline으로만 평가하며, 최소 한 배율이 1이 아니어야 한다.

예제의 기본 ore 생산률 1/게임초, 첫 마일스톤 필요 ore 10, 목표 5게임초 조건에서는 배율 2(생산률 2/게임초)가 목표를 만족하는 후보로 선택된다. 배율·선행조건·해금·정책은 원본 게임 자료로부터 추측하여 생성하지 않는다.

결과 `recommended_id`는 **모든 정책의 목표가 허용오차 안에 들어온 적격 후보** 중 기존 포트폴리오 기준으로 선택된다. 아무 후보도 적격이 아니면 `recommended_id=null`과 `recommended_scenario=null`이며, 단지 관측 시각 오차가 가장 작은 후보가 존재할 경우 `closest_fully_observed_id`에 참고용으로 별도 표시한다. 미관측 목표의 시각을 만들어내지 않는다. 실제 게임 데이터 수정·신규 콘텐츠 생성·사용자 승인·원본 게임 전체 동등성은 수행하지 않는다.


## 28일 규모 합성 경제 안전 점프 (2026-12-16)

`balance.automation_lifecycle_runtime.run_automation_lifecycle(..., accelerated=True)`는 가속 모드에서 **이론상 총 틱 수**와 실제 **경제/이벤트 평가 횟수**를 별도로 제한한다. 고정 모드에서 `max_ticks`는 기존대로 전체 틱 수의 상한이며, 가속 모드에서는 점프 가능한 총 틱을 최대 100,000,000으로 제한하고 `max_evaluations`로 실제 평가 횟수를 제한한다. 가속이 불가능한 비선형 구간은 기존처럼 매 틱 평가하여 계산 예산에 도달하면 실패한다. 계산 예산을 조용히 초과하거나 이벤트를 누락하지 않는다.

`python -m balance.structural_scenario_cli balance/examples/multiweek-safe-jump.json` 및 `python -m unittest discover -s tests -p 'test_accelerated_horizon_budget.py' -v`는 1초 간격의 28일(2,419,200 게임초) 선형 합성 예제, 고정 모드 예산 거부, 비선형 폴백 예산 초과, 가속 게임시계 상한을 검증한다. **원본 Shark 28일 실제 플레이 경과/오프라인 시간 재현이나 복합 경제 고속 동등성 인증은 아니다.**


## 환생 후 실적립 생산률 관측 (2026-12-16, 합성 경제)

`python -m balance.structural_scenario_cli balance/examples/automatic-reset-policy.json` 등의 구조 시나리오 결과에서 `post_reset_credited_rate_recovery`는 기존 `post_reset_production_rate_recovery`와 **서로 다른 지표**이다. 기존 명목 생산률은 생산 효과·소프트캡 이후의 상한 전 속도이고, 신규 지표는 재화 하드캡으로 버려진 생산을 제외해 원장에 실제 기록한 양을 해당 **관측 시간구간 길이로 나눈 평균**이다.

환생 직전 가장 최근 관측 구간의 평균을 기준선으로 삼는다. 관측 기록이 없으면 `unknown_pre_reset_interval`, 0이면 `no_positive_pre_reset_credited_rate`이며 시간은 추정하지 않는다. 회복 기록의 `recovered_at_interval_end_game_seconds`는 이벤트 점프가 포함된 구간의 끝이므로 **정확한 순간이 아니라 관측상 상한**이다. 고정 틱과 가속 계산의 구간 분할이 다르면 이 통계는 달라질 수 있으며, 엔진 상태 동등성·원본 게임 동등성·인간 경과시간 인증을 뜻하지 않는다.


## Calculator Evolution 원본 187개 경제 항목 기반 공통 모델 감사 (2026-12-15)

`python -m balance audit-native-ce --output /tmp/ce-original-money-bridge.json`.

실제 CE 1.1.37 원본 소스 마이닝 187개 항목과 초기 240초 CPU/Base 5정책 관측을 검사한다. 33ms Money 생산율이 일정한 구매 없는 구간만 공통 Decimal 경제 엔진으로 변환해 원본 Money 잔고·초당 생산량을 직접 비교한다. **프로그램 전환·CPU/Base 원본 구매 로직·전체 업그레이드 187개를 범용 모델로 재현했다는 뜻이 아니다.** [원본 자료·구간별 결과·미지원 목록](../docs/ce-native-economic-bridge.md).


## 원본 TPT 기반 신규 업그레이드 2개 동시 설계 (2026-12-15)

`python -m balance recommend-native-tpt-two-upgrades balance/examples/tpt-original-new-unlock-upgrade-targets.json --evidence-root . --output /tmp/tpt-pair-report.json`.

원본 TPT 1.3.1 Vue UI 초기 P/p11/P 3정책과 원본 파일 SHA 일치부터 확인하고 **신규 업그레이드 2개를 같은 경제에서 동시 구매**하는 가상 모델을 평가한다. 각 업그레이드의 해금·구매 시점, 가격·생산 배율·대상, 목표시간, 기존 행동 구매 지연을 비교한다. [2개 조합 탐색 및 한계](../docs/tpt-two-upgrade-portfolio.md). 가상 변경 후 TPT 원본 게임은 실행하지 않았으며 전역 최적성을 주장하지 않는다.


## 특정 생산기 전용 배율 — 신규 해금 추천 기능과 통합 (2026-12-15)

`actions.<upgrade>.boost_actions: {"producer_id":"3"}`는 전체 재화가 아니라 지정 생산기의 생산량만 ×3을 적용한다. 여러 대상 전용 배율은 생산기별로 중첩하고 기존 전역 `multiplier`는 그 이후에 적용한다. 원본 TPT 초기 P/p11/P 부분 모델과 결합해 특수 강화의 가상 영향을 시험한다. [수식·원본 검증 범위](../docs/targeted-producer-upgrade-effects.md). 신규 추천기의 `effect_mode=targeted_only` 또는 `global_and_targeted`와 `producer_targets`로 대상 생산기까지 가격·배율·해금과 공동 탐색한다.


## 실제 원본 TPT 관측에 연결한 신규 업그레이드 해금·가격·효과 추천 (2026-12-15)

`python -m balance recommend-native-tpt-upgrade balance/examples/tpt-original-new-unlock-upgrade-targets.json --evidence-root . --output /tmp/recommended-upgrade.json`.

TPT 원본 Vue UI 3정책의 첫/둘째 P 및 p11 사건/검열을 SHA-256 고정 원본 자료와 비교한 뒤, **가상 신규 1회성 업그레이드**의 해금 조건(재화 보유 또는 기존 생산기 레벨), 구매 가격 및 효과 배율을 공동 탐색한다. 정책별 해금·실제 구매·목표 도달 시각을 별도 기록한다. [구현·실행·원본 범위 제한](../docs/new-upgrade-state-unlock-designer.md). 가상 신규 업그레이드가 원본 TPT에서 실행·인증된 것은 아니다.


## 100개+ 경제의 다변수 자동 후보 탐색 (2026-12-15)

`python -m balance.large_fixture --config /tmp/mass.json --specification /tmp/impact.json --optimizer-specification /tmp/optimize.json` 생성 후, `python -m balance optimize-large /tmp/mass.json /tmp/optimize.json --output /tmp/tuned.json`.

범용 모델에 100개 요소를 유지한 상태에서 **2~30개 경제 변수를 유한 후보값으로 순차 탐색**하고, 복수 정책의 목표시간을 양방향 허용 오차로 검증한다. 적격 수치 조합만 제안하며 전체 요소의 변경 영향 분석을 덧붙인다. [계산 방식·테스트·한계](../docs/large-economy-coordinate-optimization.md). 지역 탐색이며 전역 최적·원본 게임 자동 재현의 증거가 아니다.


## 100+ 경제 요소 전체 변경 영향 분석 (2026-12-15)

`python -m balance.large_fixture --config /tmp/mass-economy.json --specification /tmp/mass-spec.json` 다음 `python -m balance impact-audit /tmp/mass-economy.json /tmp/mass-spec.json --output /tmp/mass-impact.json`.

합성 게임의 30개 생산기·50개 강화·20개 특수 생산기, 3개 재화·4개 선행 해금·환생을 **단일 연결 경제로 시뮬레이션**하고, 변경 전/후 전체 행동의 구매 횟수·첫 구매 시점, 목표 도달시간·시점별 잔고·생산율을 정책별로 대조한다. [보고서 계약과 성능 범위](../docs/large-economy-impact-audit.md). 실제 게임 원본 동등성이나 다변수 자동 최적화는 아직 검증하지 않았다.


## 실제 TPT 원본 3정책 검증 후 목표시간별 수치 역산 (2026-12-15)

`python -m balance design-native-tpt balance/examples/tpt-native-policy-specific-design.json --evidence-root . --verify-half-step --output /tmp/tpt-hypothetical-balance-report.json`

**고정 TPT 원본 Vue UI**의 P/p11/두 번째 P 사건을 즉시 구매·2초 후 구매·미구매 정책 각각 비교하고, 모델이 원본에 맞아야 지정한 **정책별 서로 다른 두 번째 P 목표시간**에 맞는 2개 경제 수치 후보를 역산한다. 미구매 정책의 우측 검열도 유지한다. [원본 사건 기준·예제·변경 수치 계산 및 한계](../docs/native-tpt-policy-specific-design.md). 새 후보는 **가상 경제**로서 원본 게임의 새 수치 실행을 검증한 것이 아니다.


## 원본 관측 성장곡선과 기준 모델 비교 후 밸런스 제안 (2026-12-15)

`python -m balance propose-calibrated balance/examples/source-backed-calibrated-economy.json balance/examples/integrated-five-cycle-design.json balance/examples/source-backed-toy-manifest.json balance/examples/source-backed-calibration-checkpoints.json --source-root . --verify-half-step --output /tmp/proposal.json`

소스에 고정된 수치와 경제 모델을 먼저 맞춘 뒤 **선언된 원본/합성 재화 잔액·생산율 체크포인트**에서 기준 성장곡선이 모두 일치할 때만 수치 제안 탐색으로 진행한다. 오차가 있으면 최적화 대신 오류시점과 항목을 보고하고 추천 JSON을 내보내지 않는다. [재현 및 원본 관측 한계](../docs/calibrated-source-proposal-gate.md). 합성 예제는 원본 실행 인증이 아니다.


## 실제 소스 숫자 출처 고정 → 최소 변경 밸런스 제안 (2026-12-15)

`python -m balance propose-from-source balance/examples/five-cycle-economy.json balance/examples/integrated-five-cycle-design.json balance/examples/source-backed-toy-manifest.json --source-root . --verify-half-step --output /tmp/proposal.json --best-config /tmp/proposed.json`

게임의 **JS/TS 최상위 숫자 상수**를 SHA-256·행 번호로 확인하고 경제 모델의 원래 값과 일치하는지 검증한 다음, 목표 성장시간에 맞는 제한된 수치 후보 중 **기존 값의 변경폭이 가장 작은 합격 표본**을 추천한다. 변경 전 정책별 목표시간, 변경 전후 상수값, 목표 오차 및 추천 후 3~5회 환생 결과를 함께 보고한다. [범위·실행 계약](../docs/source-backed-balance-proposals.md). **임의의 게임 코드를 통째로 해석하는 기능은 아직 아니며, 원본 계산식/런타임 동등성이 인증되지 않은 수치는 자동 승인하지 않는다.**


## 로컬 브라우저 성장구조 설계 실험실 (2026-12-15)

`python -m balance.web_app` 실행 후 `http://127.0.0.1:8765/`에 접속하면 **목표시간·수치 범위 입력 → 적격 후보 탐색 → 3~5회 환생 정책 그래프**까지 동일한 경제 엔진을 기반으로 웹 화면에서 분석할 수 있다. 입력 모델과 정책 JSON은 고급 편집으로 수정하고, 결과와 적격 경제 파일을 다운로드한다. 별도 웹 배포/외부 서버가 아닌 로컬 Python 도구다. [실행·입력 계약·보안·한계](../docs/local-growth-designer-ui.md).


## 통합 성장구조 설계 보고서 (2026-12-15)

`python -m balance design-report balance/examples/five-cycle-economy.json balance/examples/integrated-five-cycle-design.json --verify-half-step --output /tmp/growth-design-report.json --best-config /tmp/qualified-five-cycle.json`

여러 목표 환생 시각과 행동 정책에 맞춰 **2~3개의 경제 수치 후보를 역산**하고, 조건에 맞는 단일 후보를 선택해 **최대 5회 환생 간격·재화·생산율·가속/감속 진단**을 한 보고서에 통합한다. 적격 후보가 없으면 `no_qualified_candidate`를 반환하고, 환생 분석 및 설정 내보내기를 생략한다. [입력 계약·예제·제한](../docs/integrated-growth-design-report.md). 원본 인증 또는 자동 밸런싱 완료를 뜻하지 않는다.


## 신규: 3~5회 연속 환생 페이싱 검증 (2026-12-15)

`python -m balance cycle-pacing balance/examples/five-cycle-economy.json balance/examples/five-cycle-policies.json --prestige ascend --currency coins --count 5`

신규 합성 게임에서 여러 정책별 **실제 환생 이벤트 5회**, 회차별 구간 시간, 환생 직후 보유 재화·생산율, 이전 회차 대비 구간 단축/지연을 분석한다. 관측되지 않은 회차는 검열로 처리하며 초기 상태→첫 환생 시간과 환생→다음 환생 시간을 구분한다. [검증 범위 및 경고 기준](../docs/five-cycle-pacing-audit.md). 경고 임계값은 개발자 진단 기준일 뿐 플레이 경험의 객관적 품질 판정이 아니다.


## 목표시간 양방향 오차 + 복수 정책 역산 (2026-12-15)

`python -m balance design-target-windows balance/examples/target-window-economy.json balance/examples/target-window-policies.json --vary /currencies/coins/rate=1:3:3 --vary /milestones/first/threshold=4:6:2 --relative-tolerance 0 --verify-half-step`

기존 마감시간 이전 도달 판정만으로는 의도보다 **너무 빠른 성장**을 걸러내지 못한다. 새 명령은 목표시간±허용비율 범위에 모든 정책·모든 목표가 들어오는지 확인하고, 반 틱 재현까지 통과한 후보만 별도 JSON으로 내보낼 수 있다. [계산 기준·제약](../docs/target-window-growth-designer.md). 원본 게임 검증이나 자동 밸런싱 자격 승격은 아니다.


## 신규: 정책 대비 투자 회수시간 분석 (2026-12-15)

`python -m balance investment-recovery balance/examples/investment-recovery-economy.json balance/examples/investment-recovery-policies.json --action machine --currency coins`

구매한 정책과 미구매 등 기준 정책의 **동일 시각 유동성 잔액**을 비교하고, 첫 실제 구매 시각·구매 비용·초당 생산량 차이·잔액 역전 시각을 계산한다. 미도달은 null로 보존하며 환생으로 비교가 뒤섞인 경로는 명시적으로 차단한다. 이는 **사용자가 정의한 신경제**의 정책별 현금 회수 분석으로, CE의 원본 투자 수익률을 이미 인증했다는 뜻이 아니다. [산식·제한·합성 예제](../docs/investment-recovery-audit.md).


## 목표 시점 정책 Pareto 설계

`python -m balance policy-frontier balance/examples/goal-event-frontier-economy.json balance/examples/goal-event-frontier-policies.json --goal reach_five --currency shards`

사용자 경제에서 정책별 **목표 달성까지 걸린 게임초**와 **목표 사건 처리 직후 남은 재화**를 비교해 비지배 정책을 구분한다. 중간 이벤트 수치와 전체 시뮬레이션 최종 잔액을 혼동하지 않는다. [설계 가이드](../docs/policy-frontier-at-goal.md). 외부 원본 게임을 인증하거나 자동으로 최적 정책을 결정하지 않는다.


## 성장 곡선 수치 대조: 관측 재화·생산율 vs 설계 모델

`python -m balance compare-curve balance/examples/tpt-p11-source-cache-buy-now.json balance/examples/curve-synthetic-checkpoints.json --require-within-tolerance`

같은 초기 상태·정책·게임초 기준의 여러 체크포인트에 대해 모델 재화 잔액과 초당 생산율을 실제 값과 대조한다. 체크포인트의 사건 처리 단계와 허용 절대 오차, 원본 경로 해시를 명시한다. **동봉한 예제는 인위적인 회귀 검증용 자료**이고 외부 원본 인증을 자동으로 수행하지 않는다. [입력 계약 및 출처 제한](../docs/generic-currency-curve-comparison.md).


## 원본 TPT의 직전 캐시 기반 환생 가능 판정 (2026-12-14)

`simulation.prestige_gate_mode = "source_preproduction_cache"`를 명시한 경제에서는 직전 생산 반영 이전 캐시를 이용해 환생 자격을 판단한다. 기존 기본 `current_balance`는 유지한다. 이 설정은 원본 TPT 1.3.1의 두 번째 P 버튼이 실제 잔액 임계치보다 50ms 후 열리는 현상을 계측해 제한적으로 구현한 것이다. [원본 상태와 일치 검증](../docs/tpt-source-preproduction-reset-gate.md). 게임 전체 원본 동등성이나 자동 밸런싱 승인을 뜻하지 않는다.


## 원본 TPT 초기 상태·환생 후 상태 구분 및 50ms 오차 사례

새 재화 설정 `reset_to`를 사용하면 게임 시작 잔고와 환생 후 복구 잔고를 별도로 지정할 수 있다. 기존 `initial` 단독 모델의 의미는 유지한다. [TPT 제한 대응 경제](../docs/tpt-bounded-p11-model-comparison.md)에서는 원본 첫 P·p11 구매 시각은 맞지만 두 번째 P 실제 UI 리셋은 두 정책 모두 **원본보다 0.05게임초 빠르게 계산**됨을 기록한다. 이 차이를 임의 보정 없이 남긴다.

## 실제 원본 Shark 두 번째 Prestige 시간 관측 어댑터 (2026-12-14)

`python growth-models/shark_to_balance_observations.py --policy buy-p1 --output /tmp/shark-observations.json`

고정된 원본 Shark 첫·두 번째 Prestige 실제 UI 리셋, 구매 p1 정책, 재투자 대비 저축 및 검열 기록을 설계 모델 관측 포맷으로 변환한다. **해당 원본 2회차는 M2**, 별도 첫 s2 E4/M3 인증과 구분한다. 새 브라우저 실행·수치 자동 재현 없음. [공식 SHA/정책별 시간 계약](../docs/shark-source-observation-adapter.md).

## 실제 원본 TPT 이벤트 관측값 어댑터 (2026-12-14)

`python growth-models/tpt_to_balance_observations.py --policy buy-now --output /tmp/tpt-observations.json`

고정된 TPT 1.3.1 원본 Vue UI 실험의 첫/두 번째 Prestige와 p11 구매 시간을, 설계 모델 비교를 위한 관측 JSON으로 변환한다. 이미 측정한 게임초를 전사하는 **자료 연결**이며 새 모델의 원본 등가성 증명이 아니다. [원본 핀·검열·전제조건](../docs/tpt-source-observation-adapter.md).

## 첫·두 번째 환생 사이 목표시간 지정 (2026-12-14)

`cycle:ascend#1`은 첫 환생에서 두 번째 환생까지의 **시간 간격**이다. `prestige:ascend#2`(게임 시작부터 두 번째 환생까지의 누적 시각)와 구분된다. 기존 `design-grid`·`policy-portfolio`·`design-robust` 목표에 사용할 수 있으며, N+1번째 환생 미관측은 `null` 처리한다. [사용법](../docs/multi-goal-growth-designer.md).


## 관측 출처 파일 SHA-256 무결성 검사 (2026-12-14)

`python -m balance compare-observations MY-MODEL.json MY-OBSERVATIONS.json --verify-evidence-root /path/to/evidence`

외부 원본 실행 로그로 **선언된 파일이 지정된 디렉터리 내부에 존재하고 선언한 SHA-256과 바이트 단위로 일치하는지** 선택적으로 검증한다. 파일 바이트의 무결성과 그 파일이 실제 원본 게임을 독립 재현했다는 사실은 별개다. 자동 원본 런타임 인증은 하지 않는다. [검증 범위](../docs/observation-timing-comparator.md).


## 조건 일치·검열 구분 원본 관측 시간 대조 (2026-12-14)

`python -m balance compare-observations balance/examples/observation-contract-economy.json balance/examples/observation-contract-reference.json`

동일한 시작 상태·정책 식별자·게임초 단위를 명시한 자료에서 관측된 이벤트 시각과 모델 시각을 비교한다. 관측 종료 시까지 미도달한 데이터는 우측 검열로 취급한다. 관측 출처 및 해시는 **선언값일 뿐 자동 검증하지 않으며**, 원본 게임 인증 또는 자동 밸런싱 승인으로 표시하지 않는다. [조건/오차/검열 계약](../docs/observation-timing-comparator.md).


## 두 계층 환생과 지속 재화 통합 예제 (2026-12-14)

`python -m balance policy-portfolio balance/examples/two-layer-prestige-economy.json balance/examples/two-layer-policies.json`

첫 환생에서 보상을 유지하고 두 번째 환생에서 상위 재화를 획득하는 **사용자 정의 2계층 경제**를 실제 엔진에 입력하여, 해금·구매·연속 환생·자원 보존·정책 차이를 회귀 검증한다. 외부 게임의 원본 수치로 오인하지 않는다. [정확한 상태 전이 계약](../docs/two-layer-prestige-economy.md).


## 추가: 여러 정책에 대한 수치 후보 견고성 검증 (2026-12-14)

`python -m balance design-robust balance/examples/reset-recovery-economy.json balance/examples/reset-recovery-policies.json --vary /currencies/coins/rate=1:2:2 --vary /prestiges/ascend/threshold=7:8:2`

2~3개 매개변수 조합(최대 36개)을 2~4개 지정 행동 정책에서 각각 재실행해, **모든 정책 목표 마감시간 만족 여부 및 최악의 상대 시간오차**를 기록한다. 모든 정책을 통과한 경제 후보만 별도 JSON으로 내보낼 수 있다. 수치값·게임 장르 전반에 대한 최적성은 증명하지 않는다. [세부 지표·실행 예](../docs/robust-policy-growth-design.md).


## 신규: 환생 주기·행동 정책별 성장 회복 분석 (2026-12-14)

`python -m balance policy-portfolio balance/examples/reset-recovery-economy.json balance/examples/reset-recovery-policies.json`

동일한 사용자 경제에서 투자/수동/방치 등 2~6개 정책의 구매·환생 도달 시각, 종료 잔액과 생산율을 비교한다. 환생 전 **마지막 틱 생산속도**를 회복하는 데 걸린 게임 시뮬레이션 시간도 계산할 수 있다. 실제 환생 직전 순간 생산율과는 구분하며 제3자 원본 게임 플레이 시간으로 해석하지 않는다. [계산 규칙과 예제](../docs/policy-cycle-recovery-audit.md).


## 추가: 다중 수치 조합 탐색 (2026-12-14)

`python -m balance design-grid balance/examples/two-goal-economy.json --goal first_upgrade=3 --goal second_unlock=6 --vary /currencies/coins/rate=1:3:3 --vary /milestones/first_upgrade/threshold=6:8:2 --verify-half-step`

기존 단일 수치 `design`과 별도로 **2~3개의 값**을 최대 125개 기본 조합(최대 625개 허용)으로 동시에 조정한다. 원본 게임의 전체 밸런스를 자동 추정하는 기능은 아니며, 지표·결측·목표 편차 및 오차 확인은 [운영 가이드](../docs/multi-goal-growth-designer.md)에 설명한다.

## 신규: 여러 목표 시각을 함께 맞추는 성장 설계 후보 탐색 (2026-12-14)

`python -m balance design balance/sluice.json --goal first_collection=6 --goal collection_unlocked=30 --parameter /currencies/flow/rate --low 0.5 --high 3 --samples 11 --verify-half-step`

기존 `simulate`/`fit`/`sensitivity`를 보존하면서, 한 개 수치 매개변수의 후보들을 공통 정책으로 실행하여 여러 해금 목표 시간의 편차를 함께 평가한다. 미도달은 결측으로 보고하고 절반 틱 재검증을 선택할 수 있다. **원본 게임 수치 자동 추론·전역 최적·자동 밸런스 승인 기능이 아니다.** [상세 계약 및 한계](../docs/multi-goal-growth-designer.md).


## 원본 기반 Shark 첫 s2 구매 목표 조회 (2026-12-11)

`python growth-models/goal_policy_selector.py --segment shark-first-s2-reserve-320s --goal first_s2=200 --goal shark_level_7=180`는 같은 10Hz 원본 부분 실험의 3정책에서 **s1-stop120-s2once**만을 관측된 목표 달성 후보로 반환한다. [근거 보고서](../reports/shark-first-s2-reserve-320s-20261211.md). 새 경제의 가격을 생성하지 않으며, 사용자 게임의 생산·해금·비용 조정에는 별도의 `python -m balance fit`과 승인된 경제 모델이 필요하다.


## 기존 게임의 원본 기반 관측 정책으로 목표시간 후보 조회 (2026-12-11)

[정책 선택기 사용 가이드](../reports/goal-policy-selector-20261211.md) · `python growth-models/goal_policy_selector.py --segment ce-cpu-base-reserve-240s --goal first_cpu=135 --goal first_base=140`.

새 경제의 파라미터를 조정하는 `python -m balance fit`과 구분한다. 이 조회기는 CE/DD/Shark 원본 부분 시뮬레이션(M2)에서 **이미 관측된** 정책을 선택할 뿐, 신규 경제의 비용·생산·환생 계수를 자동 생성하거나 정상 플레이 시간을 예측하지 않는다. 서로 다른 초기 상태 및 null 미도달을 비교하지 않고, 기존 자동 밸런스 증거 게이트를 우회하지 않는다.


Python 3.11 이상에서 신규 경제의 시간대별 재화, 생산량, 구매, 프레스티지, 해금, 제한 진입을 측정한다. 방치, 일정 주기의 수동 입력, 우선순위 자동 전략을 비교할 수 있다. `sluice.json`은 신규 설계 예시다.

## 실행

저장소 루트에서 실행한다. 시간 단위는 초다. CLI JSON의 수치는 정밀도 보존을 위해 문자열로 출력된다.

```sh
python -m balance simulate balance/sluice.json --summary
python -m balance simulate balance/sluice.json --mode manual --summary
python -m balance simulate balance/sluice.json --mode idle --summary
python -m balance simulate balance/sluice.json --plot /tmp/sluice.png --output /tmp/sluice.json
python -m balance graph balance/sluice.json --output /tmp/sluice.dot
python -m balance sensitivity balance/sluice.json first_collection /currencies/flow/rate=1.1 /milestones/first_collection/threshold=1.1
python -m balance fit balance/sluice.json first_collection 6 /currencies/flow/rate 1 2
python -m unittest discover -s tests -p test_balance.py -v
```

성장 그래프는 Matplotlib이 설치된 경우 사용할 수 있다. DOT 파일은 Graphviz와 호환된다. 전체 보고서는 틱별 생산과 잔고를 포함하며, 요약 보고서는 첫 이벤트 시간, 발생 횟수, 마일스톤 간격, 최종 상태를 담는다.

## 모델 계약

- 재화는 초기값, 초당 기본 생산량, 잔고 하드캡과 생산량 소프트캡을 지정한다. 지정한 정밀도의 Python Decimal을 사용한다. 수치 입력에 문자열 또는 JSON 숫자를 사용한다.
- 현재 레벨이 `n`인 구매의 비용은 `기본 가격 × ratio^n × scaling_ratio^max(0,n-scaling_start)`다. 스케일링을 생략하면 두 번째 지수 항을 생략한다. 여러 재화를 한 번의 구매에서 함께 소비할 수 있다.
- 생산 효과는 기본 생산과 시설별 레벨당 생산을 합산한 후 업그레이드 배율을 곱한다. 이후 보유량 효과 `1 + 재화 보유량 × 계수`를 곱하고, 생산량이 제한 시작점 `s`를 넘으면 `s × (생산량/s)^p`를 적용한다. 잔고에는 틱 생산과 프레스티지 지급을 반영할 때 하드캡을 적용한다.
- 마일스톤은 지정 잔고와 선행 마일스톤을 요구하고, 달성 후 계층 초기화에도 유지된다. 첫 충족 시각을 기록한다.
- 프레스티지 보상은 `floor((현재 잔고/요구량)^지수)`다. 지정 재화는 초기값으로, 지정 시설 및 업그레이드 레벨은 0으로 복구된다. 보상 재화와 지정하지 않은 데이터는 유지된다.
- 방치는 구매와 프레스티지를 수행하지 않는다. 수동은 설정한 주기마다 우선순위에서 가능한 행동을 최대 한 번 수행한다. 우선순위 자동 전략은 실행 시각과 선택적인 마일스톤 조건을 충족한 후, 틱마다 가능한 첫 행동을 반복한다. 모델에 둘 이상의 자동화 큐나 개별 행동 주기를 정의하는 기능은 아직 없다.
- 매 틱 초에 해금을 평가하고 거래를 처리한 뒤 해당 시점의 생산률을 계산한다. 틱 끝까지 생산률이 일정하다고 가정하며, 종료 시각에도 조건과 거래를 평가한다. 도달 시각·효과가 틱 크기에 민감하면 절반 크기 틱으로 검증한다.
- 진척 불가 진단은 하드캡 충돌, 관측 구간 내 미도달, 최종 생산 전무, 같은 틱에서 의사결정에 영향을 주는 상태의 반복, 거래 예산 소진을 보고한다. 실제 도달 불가가 증명된 경우는 기준보다 낮은 하드캡처럼 모델에서 논리적으로 확인되는 조건이다.

## 목표 역산과 측정 예시

수문 연구소 예시에서 `duration=600`, `step=0.25`로 실행했을 때, 우선순위 전략의 첫 심사는 91.50초이며 수동의 첫 심사는 100.00초였다. 두 번째 허가 획득은 각각 169.00초, 184.00초였다. 방치 정책에선 600초 내 자동화 잔고 조건과 심사 조건을 달성하지 못했다.

최초 기준인 유량 8을 6초 안에 달성하려면 역산한 단위 시간당 유량은 약 1.333333334다. 구간 양 끝에서 목표 충족 결과가 달라야 하고, 중간 샘플에서 충족 여부가 단조여야 이분 탐색을 시작한다. 탐색 구간 전체의 단조성을 증명하는 검사는 현재 범위 밖이다. 쇼핑 순서 변화가 최적점에 영향을 주면 여러 구간을 따로 훑는다.

같은 목표의 기본 생산과 목표 임계값을 각각 10% 높이면 독립 효과와 동시 효과를 실험할 수 있다. 예시에서 결합 상호작용 `t(동시)-t(생산만)-t(임계만)+t(기준)`은 −0.25초다. 해당 결과에는 0.25초 틱으로 처리한 도달 시간의 반올림 영향도 포함된다. 민감도는 선택한 변경 폭을 적용한 전체 조합을 실행하며, 둘 중 하나라도 미도달이면 시간 차를 null로 기록한다. 한 번에 최대 8개 변수를 지정할 수 있다.

외부 게임의 런타임을 재현하는 검증에는 해당 게임의 수치 엔진, 틱·오프라인 규칙, 효과 순서와 저장 마이그레이션을 별도로 연결해야 한다. 이 도구에서 기록하는 시간은 지정한 모델과 전략의 결과다.

## 원본 VM에서 관측된 첫·두 번째 Prestige 목표시간 선택 (2026-12-11)

[Shark/TPT 원본 정책의 관측 마감시간 전용 CLI](../reports/native-prestige-time-selector-20261211.md) · `python growth-models/native_prestige_time_selector.py --segment shark-first-prestige --deadline 3600`. Shark 첫 Prestige는 상한600 정책에서 3052.4초, TPT 두 번째 Prestige는 p11 즉시 구매에서 10초. 각 **다른 게임의 시작 조건과 서로 다른 가상 시계**를 비교하거나 정상 인간 플레이 시간으로 해석하지 않으며, 미관측 목표는 null, M2 및 자동 밸런싱 불가를 유지한다.
