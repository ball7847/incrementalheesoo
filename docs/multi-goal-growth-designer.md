# 다중 성장 목표 설계 후보 탐색

**범위:** 이 명령은 사용자가 작성한 신규 경제 JSON에서 **한 수치 매개변수의 유한한 후보들**을 실제 `balance` 시뮬레이터로 실행·비교한다. 원본 증분형 게임의 전체 수치가 자동으로 복제되는 기능이 아니며, 전역 최적점이나 실제 플레이어 소요 시간을 보장하지 않는다.

## 실행

최소 재현 가능한 신규 경제 예시(기본 생산 1coin/s, 첫 목표 6coin, 둘째 목표 12coin):

```sh
python -m balance design balance/examples/two-goal-economy.json --goal first_upgrade=3 --goal second_unlock=6 --parameter /currencies/coins/rate --low 1 --high 3 --samples 3 --verify-half-step
```

이 예시는 초당 생산량 **2**일 때 두 목표를 각각 3초·6초에 충족하는지 검증할 수 있다. 원본 게임에서 채굴한 수치가 아닌 설계 도구의 독립 동작 예제다.


```sh
python -m balance design balance/sluice.json --goal first_collection=6 --goal collection_unlocked=30 --parameter /currencies/flow/rate --low 0.5 --high 3 --samples 11 --verify-half-step --output /tmp/design-candidates.json
python -m unittest discover -s tests -p 'test_balance_designer.py' -v
```

- `--goal MILESTONE=SECONDS`: 이미 모델에 등록된 마일스톤의 희망 도달 시간. 여러 번 지정 가능(최대 12개). 목표값은 0보다 크고 시뮬레이션 길이 이하여야 한다.
- `--parameter`: 한 번에 수정할 경제 수치의 절대 JSON Pointer. 예: `/currencies/flow/rate`, `/actions/channel/cost/flow`.
- `--low`, `--high`: 0 이상인 유한한 수치 후보 탐색 범위(`low < high`).
- `--samples`: 2~101개의 균등 간격 표본. 미검증 구간을 보간해 최적값으로 선언하지 않는다.
- `--verify-half-step`: 후보마다 같은 경제를 절반 틱 크기로 추가 실행하여 목표 도달 시각 차이를 기록한다. CPU 비용이 대략 2배 증가할 수 있다.

## 추천 후보를 실행 가능한 경제 설정으로 저장하기

기존 `design` 명령의 **표본 내 최소 오차 후보**가 모든 목표를 관측했다면 별도 JSON 설정 파일로 내보낼 수 있다. 다음 명령은 마감시간도 충족해야 내보내도록 제한한다.

```sh
python -m balance design balance/examples/two-goal-economy.json --goal first_upgrade=3 --goal second_unlock=6 --parameter /currencies/coins/rate --low 1 --high 3 --samples 3 --verify-half-step --require-deadlines --best-config /tmp/two-goal-candidate.json
python -m balance simulate /tmp/two-goal-candidate.json --summary
```

- `--best-config PATH`: 완결된 최상위 표본 후보의 변경된 설정 JSON을 기록한다. 입력 파일은 변경하지 않는다. 목표 미관측 후보는 출력하지 않는다.
- `--require-deadlines`: 위 내보내기 옵션을 사용할 때 목표 시간 이내 달성 검사를 추가한다. 절반 틱 검증을 켰다면 두 실행 모두 마감시간을 충족해야 한다.
- 이 출력은 **검토·편집 가능한 신규 경제 초안**이지 게임에 자동 반영되는 파일이 아니다. 원본 게임과의 정합성이나 모든 정책·틱에서의 성공을 보장하지 않는다.

## 신규: 2~3개 매개변수의 유한 조합 탐색

`design-grid`는 기존 `design`의 한 변수 제약을 넘어, 모델에 실제 존재하는 숫자 두세 개를 한 번에 조절한다.

```sh
python -m balance design-grid balance/examples/two-goal-economy.json --goal first_upgrade=3 --goal second_unlock=6 --vary /currencies/coins/rate=1:3:3 --vary /milestones/first_upgrade/threshold=6:8:2 --verify-half-step --require-deadlines --best-config /tmp/two-parameter-economy.json
python -m balance simulate /tmp/two-parameter-economy.json --summary
```

- `--vary POINTER=LOW:HIGH:COUNT`를 2회 또는 3회 지정한다. 각 축은 균등 간격 2~25개 값이다.
- 기본 평가 상한은 **총 125개 후보**, `--max-candidates`로 낮추거나 최대 625개까지 높일 수 있다. 조합 수가 예산보다 크면 실행 전에 중단한다. 또한 고정된 시뮬레이션 틱과 후보 수를 바탕으로 정상·절반 틱 실행 합산 최대 500만 틱을 넘는 경우 시작 전에 거부한다.
- 목표는 기존 `--goal` 형식이며 1~12개를 받는다. 목표 시각은 양수이고 시뮬레이션 종료 시각 이내여야 한다.
- 동일한 시뮬레이션 정책으로 모든 조합을 별도 실행하고, **목표 전부 관측 → 정규화 절대 시간 오차 합 최소 → 변수값 순**으로 정렬한다.
- `--verify-half-step`는 각 후보를 절반 틱 크기로 재실행한다. `/simulation/...` 변경은 금지하고 재화·행동·마일스톤·환생·잔액 부스트 경로의 숫자만 변경 가능하다. `--best-config`는 최고 후보의 경제 JSON 초안만 별도로 출력하며 `--require-deadlines`는 원래 틱과 선택 시 절반 틱에서 모든 마감시간을 충족해야 출력한다.
- 정상 게임의 동적 수식 전체를 자동 추출하거나 최적해를 수학적으로 증명하지 않는다. 표본 그리드 밖의 수치는 평가하지 않는다. **원본 런타임 검증 및 자동 밸런싱 승인 플래그는 false**다.

### 환생 간격을 누적 시간과 분리해서 목표로 지정

`cycle:review#1`은 **첫 번째 review 환생과 두 번째 review 환생 사이** 소요 게임초를 뜻한다. `cycle:review#2`는 두 번째와 세 번째 환생 사이 간격이다. `prestige:review#2`는 게임 시작부터 두 번째 환생까지 누적 시간이다. 두 값을 혼동하지 말 것.

```sh
python -m balance design-grid balance/examples/reset-recovery-economy.json --goal prestige:ascend#1=3 --goal cycle:ascend#1=3 --vary /currencies/coins/rate=1:2:2 --vary /prestiges/ascend/threshold=7:8:2
```

환생이 충분히 발생하지 않았으면 `null` 미도달로 처리하며, 환생 간격이 적합하더라도 첫 환생 시각까지 적합하다는 뜻은 아니므로 두 목표를 함께 입력할 수 있다. 이 확장은 `policy-portfolio`, `design-grid`, `design-robust` 및 관측 대조의 목표 해석에도 동일하게 적용된다. 이벤트 횟수 `N`은 1~50이고 추가로 N+1번째 환생이 관측되어야 한다.

## 추가: 첫 구매·첫 환생·두 번째 환생 목표시간

`design-grid`는 마일스톤 이름뿐 아니라 시뮬레이션 엔진에서 **실제로 발생한 N번째 이벤트 시각**을 목표로 사용할 수 있다.

- `purchase:channel#1` — `channel` 강화의 첫 실제 구매 이벤트
- `prestige:review#1` — `review`의 첫 실제 환생
- `prestige:review#2` — 같은 환생의 두 번째 실제 실행

`#N`은 1~50 사이 양의 정수여야 한다. 모델에 해당 행동·환생이 정의돼 있어야 하며, 실행 구간에서 N번째 이벤트가 발생하지 않으면 **null 미도달**로 처리한다. 환생 가능 상태와 실제 리셋 수행 시각은 다를 수 있으므로 후자를 기록한다. 본 기능의 시간은 사용자 정의 경제 모델에서 나온 **시뮬레이션 결과**이며 원본 게임의 정상 플레이 시간이나 사람 평균을 뜻하지 않는다.

예시:

```sh
python -m balance design-grid balance/sluice.json --goal prestige:review#1=120 --goal prestige:review#2=200 --vary /currencies/flow/rate=0.8:1.2:3 --vary /prestiges/review/threshold=300:400:3 --verify-half-step
```

이 명령의 목표 시간은 **설계자가 선택한 예시**이며 실제 결과를 보장하지 않는다. 실제 관측·목표 충족 여부는 출력된 후보별 `times`와 `missing_targets`로 확인한다.

## 결과 해석

각 후보는 기존 엔진의 우선순위·수동·방치 정책을 **동일 조건**으로 재실행하고, 해당 마일스톤의 최초 도달 시각을 비교한다.

- `complete`: 목표 마일스톤을 모두 주어진 실행 구간 안에 관측했는가.
- `meets_all_deadlines`: 모든 마일스톤이 지정 목표 시각 **이전 또는 그 시각까지** 관측됐는가.
- `deviations_seconds`: 관측 시간 - 목표 시간. 양수는 지연, 음수는 조기 도달.
- `normalized_absolute_timing_error`: 모든 목표가 관측된 후보에서만 `sum(abs(observed_i - target_i) / target_i)`. **조기 도달도 희망 페이싱에서의 차이**로 평가한다.
- `missing_targets`: 미관측 목표 명단. 결측을 0이나 무한 시간의 가짜 관측값으로 바꾸지 않는다.
- `half_step_times` 및 `tick_disagreement_seconds`: 절반 틱 재실행 결과와 원래 틱 결과의 차이. 차이가 0이어도 다양한 틱·정책에서 동일함을 증명한 것은 아니다.
- `best_sample`: 모든 목표를 관측한 후보를 우선으로, 그 안에서 상대적 시간 편차 합이 가장 작은 **측정된 표본**. 목표 마감시간 준수만으로 순위를 지정하지는 않으므로 필요 시 `meets_all_deadlines`도 확인한다.

## 검증 및 한계

사용자가 직접 작성한 시스템의 수치 계산용 도구다. 외부 게임 원본의 환생, 다중 자동화 큐, 오프라인 처리, 비선형 비용을 해당 JSON에 옮기려면 별도 출처·상태·틱 정합성 증거가 필요하다.

**새 원본 런타임 검증 아님.** 탐색되는 매개변수는 1개이며 표본 수와 구간 밖의 최적성은 보장하지 않는다. `automatic_balance_ready`, `original_runtime_verified`, `global_optimum_proven`은 모두 `false`로 반환한다. 기존 마이닝 인증(E4/M3 제한 2구간)이나 완성률을 올리지 않는다.

다음 도구 개발 단계는 사용자 입력 스키마 검증 강화, 복수 매개변수 후보의 제한된 조합 탐색, 목표 이벤트를 여러 게임 구간에 이어 붙이는 성장 모델 계약, 원본 독립 실행과의 오차 측정이다.
