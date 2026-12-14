# 여러 플레이 정책에 대한 성장 수치 설계 검증

이 기능은 **사용자가 작성한 신규 경제**에서 고정된 2~3개 수치 축의 후보를 만들고, **동일한 후보 경제에 2~4개 행동 정책을 각각 적용**해 목표 이벤트 시간을 검사한다. 원본 제3자 게임의 새 플레이 데이터나 전역 최적화 증거가 아니다.

## 실행

```sh
python -m balance design-robust balance/examples/reset-recovery-economy.json \
  balance/examples/reset-recovery-policies.json \
  --vary /currencies/coins/rate=1:2:2 \
  --vary /prestiges/ascend/threshold=7:8:2
```

위 정책 파일은 [기존 정책 비교 예제](../balance/examples/reset-recovery-policies.json)로, 즉시 투자·2초마다 수동 행동·방치를 모두 포함한다. 방치는 이 실험의 실제 환생 목표를 충족하지 못하므로 **모든 정책 성공 조건**에서는 부적격 후보가 발생하는 것이 정상이다.

실제 검토용 경제 JSON을 내보내려면 설정에서 정책을 목적에 맞게 선택하여 모든 정책이 목표를 달성한 경우에만 다음을 사용한다.

```sh
python -m balance design-robust MY-ECONOMY.json MY-POLICIES.json \
  --vary /currencies/coins/rate=1:2:2 \
  --vary /prestiges/ascend/threshold=7:8:2 \
  --best-config /tmp/review-candidate.json
```

## 결과 계약

- 각 후보에 **똑같은 출발 상태·틱 간격·경제 수식**을 적용한다.
- 각 정책의 `prestige:<id>#N`, `purchase:<id>#N`, 마일스톤 이벤트 도달 시간을 기록한다.
- `all_policies_observed`: 명시한 모든 정책에서 요청한 이벤트가 관측됐는가.
- `all_policies_meet_deadlines`: 모든 정책이 모든 목표를 지정 시점 이내 달성했는가.
- `worst_case_normalized_timing_error`: 정책마다 `sum(abs(관측시각-희망시각)/희망시각)`을 계산한 후 **최대값**. 어느 정책이라도 이벤트가 미관측이면 null.
- 정렬은 **모든 정책의 마감시간 충족** → **모든 정책 이벤트 관측** → **최악 정책의 목표시간 상대 오차 최소** → **수치 오름차순 동률 해소**.
- `--best-config`는 **모든 정책에서 기한을 충족한** 선별된 후보만 내보낸다. 원본 경제는 수정하지 않는다.

## 실행량·검증 범위

- 2~3개 수치 축, 최대 36개 조합, 정책 2~4개. 총 정상 틱 평가 예산은 120,000개 이내.
- 수치 축 생성은 기존 `design_grid`를 재사용한다. 그 기본 정책 결과는 **후보 생성용**이고, 실제 정책별 결과는 별도로 `policy_portfolio`에서 재실행한 관측이다.
- 정책 간 타당한 비교를 위해 출발경제와 시뮬레이션 길이·틱을 고정한다.
- 반례인 미도달은 null로 남긴다. 평균이나 최적 전략을 추정한 것으로 해석하지 않는다.
- 출력 플래그 `source_runtime_verified=false`, `automatic_balance_ready=false`, `global_optimality_proven=false` 유지.
- 신규 게임 실제 플레이 경로와 비교, 다중 계층 효과와 오프라인 처리, 실제 사람 행동 시간, 동시 전략 전역 최적의 인증은 별개 후속 과제다.

## 테스트

```sh
python -m unittest discover -s tests -p 'test_balance_robust.py' -v
python -m unittest discover -s tests -v
```
