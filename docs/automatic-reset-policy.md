# 조건 기반 자동 환생과 보수적 하이브리드 경계

기존 예약 환생(reset_schedule)은 유지한다. 신규 `automatic_reset_policy`는 사용자가 선언한 synthetic 구조 내에서만 평가한다. 각 규칙은 id, earliest_time, min_interval, max_executions 네 필드이며 해당 reset의 requires를 만족한 첫 틱에 실행한다. 최소 간격은 양수이며 고정틱에 정렬되고, 예약 환생도 같은 ID의 cooldown을 갱신한다. 자동 실행 횟수 제한은 자동 실행만 계산한다.

순서: milestone/layer closure → 예약 환생(기존 순서) → 재평가 → 정책 순서의 조건 기반 자동 환생(각 규칙 한 번, 실행마다 closure) → 수동 입력 → 자동화 unlock/purchase/activation/trigger → 생산. 같은 ID 예약 환생 직후 자동 실행은 cooldown으로 막는다. 원본 게임의 자동 환생 정책을 자동 추정하지 않는다.

가속 시 cooldown 만료/다음 틱 재평가가 boundary가 된다. 기존 코드의 late-phase 자동 구매가 다음 틱 flag/환생을 충족하는 경우와 구매한 자동화가 잔액 해금 조건을 다시 충족하는 경우도 누락되지 않도록 경계를 보강한다. 비선형 fallback 기존 규칙 유지.

```sh
python -m balance.structural_scenario_cli balance/examples/automatic-reset-policy.json
python -m unittest discover -s tests -p 'test_automatic_reset_policy.py' -v
```

8개 테스트: 짧은 fixed↔hybrid 반복 환생, 예약 우선순위, 두 레이어 보상/리셋 순서, late purchase의 다음 틱 경계, 기구매 자동화 재해금, 가상 28일/일일 조건 환생 장기 계산, 미도달, 잘못된 규칙. 장기 28일 테스트는 fast만 실행하고 짧은 비교를 장기 전체 fixed 비교로 승격하지 않는다. 전체 CI 및 실제 실행 결과는 최신 PR에서 확인.

다음: A/B/C 포트폴리오의 policy별 automatic_reset_policy 및 반복 자동 환생 목표 연결, 후보 생성, 실제 원본 자동 환생 특수 규칙 교차검증. 사용자 실제 현실 28일 또는 원본 전체 인증은 아님.
