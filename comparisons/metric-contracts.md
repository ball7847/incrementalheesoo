# 성장 모델 공통 지표 계약 (버전 1)

[상위 운영 기준](../docs/growth-model-first-mining.md) · [구간 템플릿](../growth-models/SEGMENT-TEMPLATE.md)

이 문서는 각 게임의 **다른 재화 체계**를 무리하게 같은 숫자로 환산하지 않으면서, 목표 도달·리셋·자동화 경험을 측정하는 공통 지표의 정의와 단위를 고정한다. 식은 분석용 정의다. **현재 6게임에 모든 지표가 실측되었다는 뜻이 아니다.**

## 기록 공통 열

- `game_id`, `version_id`, `segment_id`, `policy_id`, `policy_params`
- `start_state_provenance`: `game_initialization`, `verified_save`, `externally_observed`, `injected`
- `evidence_level`, `model_level`, `reference_source`, `source_sha256`
- `time_basis`: `game_seconds`, `wall_seconds`, `offline_simulated_seconds`, `ticks`
- `event_name`, `goal_predicate`, `start_timestamp`, `event_timestamp`, `observation_horizon`
- `metric_id`, `metric_value`, `unit`, `not_applicable`, `missing_reason`, `precision`, `uncertainty`
- `action_budget`, `random_seed`, `scheduler`, `known_missing_modifiers`
- `reference_error`, `trace_path`, `notes`

### 결측·유효성 구분

| 상태 | 기록 방식 | 의미 |
|---|---|---|
| 실제 관측한 0 | `metric_value: 0` | 참된 영(零), 미측정이 아님 |
| 아직 미관측/목표 미달 | `metric_value: null` + `missing_reason` | 사용한 관측 구간에서 결과 없음 |
| 게임에 구조적으로 없음 | `not_applicable: true` | 예: 프레스티지가 없는 게임의 프레스티지 회복 |
| 수치 계산 불가 | `null` + `missing_reason: invalid_numeric` | Infinity/NaN/0분모/엔진 미지원 등 |
| 원본 조건 불명 | `null` + `missing_reason: unverified_condition` | 가설로 채우지 않음 |
| 가상으로 주입한 도달 시간 | 관측값 + `start_state_provenance: injected` | 실제 플레이 평균·정상 플레이 도달시간으로 보고 금지 |

Infinity가 원본 게임의 **유효한 수치 계층**을 표현하는 경우는 엔진 값을 원문 그대로 기록한다. 숫자 0이나 일반 유한 실수로 임의 변환하지 않는다.

## 지표별 엄밀한 정의

| ID | 정의/계산 | 단위 | 필수 경계/주의 |
|---|---|---|---|
| `time_to_event` | `t_first_valid_event - t_start` | 시작 시점과 같은 시간 단위 | 미도달 null + 관측 종료시각 |
| `unlock_interval` | `t_unlock_B - t_unlock_A` | 시간 | B가 미도달이면 null |
| `recovery_time` | `min(t>=reset_t: state_metric(t)>=pre_reset_baseline) - reset_t` | 시간 | **어느 재화/생산량을 복구하는지** 기록; 재화가 같지 않으면 비교 금지 |
| `purchase_payback_time` | 구매와 미구매의 동일 출발 상태 시뮬레이션에서 누적 순자산 차이가 초기 지출을 보전하는 최초 시간 | 시간 | 다중 재화는 환산 규칙 없으면 직접 계산 금지. `price/extra_rate`는 단순 근사 |
| `production_rate` | 원본 시간 기준 유효 생산량 | 해당 재화/시간 | 수익률이 아닌 단위 있는 생산량 |
| `growth_factor` | `output_end / output_start` | 무차원 | 시작값 0·비유한이면 null 및 사유 |
| `log10_growth` | `log10(output_end)-log10(output_start)` | log10 차원 | 양수·유한 엔진 상태에서만 |
| `reset_reward_rate` | `reward / cycle_duration` | 해당 게임 보상/시간 | 해당 게임·동일 보상만 비교 |
| `active_actions` | 인간이 직접 입력한 명령 호출 수 | 횟수 | 자동 클릭/구매와 분리 |
| `automatic_actions` | 자동화에 의한 명령 호출 수 | 횟수 | 자동화 켜짐과 실제 성공 횟수 구분 |
| `automation_uplift` | 고정 목표 지표의 자동화 시나리오와 비자동화 대조군 간 차이 또는 비율 | 목표 지표에 따름 | 양 정책의 해금·비용·행동 예산을 명시 |
| `idle_time_share` | 유효 수동 명령 없이 경과한 시간/전체 관측 시간 | 0~1 | 원본 오프라인 진행과 단순 입력 없음 구분 |
| `failure_or_blocker` | 게임의 특정 조건 때문에 목표를 달성하지 못한 이유 | 분류값 | 가격/해금/소프트캡/저장/엔진 불일치 |

## 정책 비교 계산

두 정책 A/B의 목표 도달 시각을 `t_A`, `t_B`라고 하자.

- **절대 개선 시간**: `delta_seconds = t_B - t_A` (A가 더 빠르면 양수).
- **B 대비 개선율**: `(t_B - t_A)/t_B` (단 `t_B>0`이고 둘 다 실제 동일 시간 단위로 관측).
- **생산 증가율**: `(rate_A/rate_B - 1)` (같은 자원과 단위, `rate_B>0`).
- **구매 회수**: 구매하지 않았을 때의 누적 산출량과 비교하되 초과 지출/기존 재화/재투자/다른 보상은 별도로 모델링한다.
- **정밀도 검사**: `abs(model-reference)` 및 `abs(model-reference)/max(abs(reference), epsilon)`을 함께 보되 epsilon을 사전 근거 없이 선택하지 말 것. 다층 수치는 원본의 지수/로그 표현을 직접 비교.

*실제 관측된 숫자와 예시 숫자를 섞지 않는다.* 예를 들어 DD 원본 일부 식 기반 정책 모델에서 `(7652-7112)=540초`, `540/7652≈0.07057`이지만 이는 **해당 정책의 모의 성장 경로**이지 전체 플레이 평균이나 원본 게임의 글로벌 밸런싱 기준이 아니다.

## 교차 게임 비교 규칙

1. **동등 이벤트 쌍**을 선언한다. 예: 첫 생산시설 구매, 첫 복수 통화 진입, 첫 리셋, 첫 자동화 개시. 이벤트 이름만 같아도 실제 기능이 다르면 같은 지표 묶음으로 만들지 않는다.
2. **정책·시작 상태·행동 예산**을 명시한다. 한 게임만 초당 1클릭을 허용한 비교는 적극 플레이 효율 비교로 사용하지 않는다.
3. 각 게임의 내부 절대 생산값은 재화 단위가 다르면 직접 합산하거나 순위를 매기지 않는다. 회수 시간, 리셋 구간 비율, 해금 간격 같은 *조건·단위가 일치하는* 비교를 우선한다.
4. 원본 검증 상태는 반드시 `E/M` 또는 근거 설명을 병기한다. E2 가상 주입 구간과 E4 정상 도달 구간을 같은 신뢰도로 평균내지 않는다.
5. **플레이어 만족도·피로도·재미**는 원본 수치만으로 확인되지 않는다. 시간·행동량은 이들에 관한 설계 가설의 근거일 뿐 직접 측정치가 아니다.

## 보고서 필수 최소 형식

- 비교 목표, 동일 기준선, 시나리오 정책명과 정확한 실행 명령.
- 소스 고정 해시, 시간 원점과 단위, 시작 상태와 목표 판정식.
- 원본 함수를 실행한 부분/모사한 부분, 교차 검증 수준.
- 절대값과 비율 계산식 및 자릿수, 미측정/미도달 상태.
- 정책별 반례/예외 조건 및 최종 사용 허용 범위.

이 계약은 지표 정의를 제공할 뿐, 특정 게임에 `E4`, `M4` 인증을 부여하지 않는다.
