# P3/P9 대표 전환점 검증용 체크포인트·장기 가속 JSON CLI

기존 JSON CLI에 accelerated, max_ticks, max_evaluations, checkpoint_times 필드를 추가한다. 시간을 소수점 고정 틱에 맞춰 직접 입력하여, 그 시점의 환생/자동화/레이어/마일스톤 처리가 완료된 **정확한 상태**를 추출한다.

## 입력 예시

```json
{
  "accelerated": true,
  "max_ticks": 50000000,
  "max_evaluations": 10000,
  "checkpoint_times": ["0", "100", "2419200"]
}
```

이는 기존 economy/structure/duration/step 설정에 덧붙일 필드다. 별도 독립 JSON은 전체 설정이 아니므로 실행 대상이 아니다.

- checkpoint_times는 오름차순·중복 없는 배열 100개 이하, 0~duration 범위, step 정렬 필수.
- 고속 점프는 다음 체크포인트를 절대 넘어가지 않고 그 경계에서 전체 tick 사건을 처리한다.
- 각 checkpoint_snapshots에는 state (재화·행동 레벨·마일스톤·레이어·자동화 활성/환생 수), 그 시점까지 event_count, 자동구매 트리거·실행 수를 기록한다.
- 기본 accelerated=false는 종전 고정틱 경로. 단 기존 max_ticks 기본 10만과 동일한 안전 제한은 유지한다.
- accelerated=true일 때만 큰 max_ticks를 명시하여 장기 합성 게임시간을 분석할 수 있으며 실제 평가 횟수 max_evaluations와 이벤트 수 예산은 별도 제한한다.
- 전체 결과의 evaluation_mode, tick_evaluations, theoretical_fixed_tick_evaluations, fixed_ticks_avoided, accelerated_jumps는 사실 기반 계산량 지표다. CPU 속도비를 근거 없이 만들지 않는다.

검증은 같은 입력의 고정틱 전체 지평/각 체크포인트에서 일찍 멈춘 독립 실행과 모든 상태·기록을 비교한다. 합성 28게임일(2,419,200초)을 0.05초 틱으로 계산할 때 0/100/2,419,200초 체크포인트를 3회 평가로 기록하는 단순 일정생산 예제가 포함된다.

중요: 사용자의 Shark 첫 엔딩 **현실 28일**을 28게임일로 간주하지 않는다. 대표 전환점 검증 대상은 원본에서 실측한 경계에 한정해야 한다. 원본 전체 게임 패리티와 자동 밸런싱 적격은 불변이다.

실행: python -m balance.structural_scenario_cli balance/examples/automation-layer-prestige-scenario.json --output /tmp/timeline.json

테스트: python -m unittest tests.test_representative_checkpoints -v 및 전체 CI 10/10 성공 후 병합.
