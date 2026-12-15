# P3 고속 계산 통합: 안전한 idle-only 경로

`balance.fast_idle.run_fast_idle(model, Policy(priority=(), mode="idle"), duration, step)`

기존 `balance.engine.run`의 생산율 계산 및 마일스톤 평가 객체와 P3 `jump_to_next_event`를 실제로 연결한 **opt-in 고정 생산율·방치 정책 경로**. 원본 게임의 모든 행동이 포함된 엔진은 아니다. 원본 전체 플레이 검증으로 사용하지 않는다.

## 허용 조건
- `mode=idle`, 빈 행동 우선순위, 시작 지연/활성 선행 조건 없음.
- 재화 의존 `boost_by_balance`, 하드캡, 효과 있는 소프트캡 없음.
- 생산율은 시뮬레이션 중 일정함. 마일스톤은 현재 모델에서 이벤트 플래그일 뿐 생산을 바꾸지 않음.
- `duration/step`은 정수이며, `Decimal` 계산이 모델 정밀도에서 정확함. 반올림 필요 시 실패, 기존 고정틱 경로를 사용해야 함.
- 해금·레이어·자동화·환생의 원본 복합 상태 전이는 포함하지 않음.

## 동작
1. `Simulation.milestones`로 0시각 사건을 확인.
2. 미달성 마일스톤의 재화 임계점까지 최소 정수 틱 점프.
3. 기존 `Simulation.milestones`로 동일 시각의 선행 마일스톤 연쇄 달성 확인.
4. 사건이 없으면 목표 시간까지 일괄 계산.
5. `fixed_ticks_avoided`, `jump_count`와 이벤트·잔액·생산율을 반환.

정밀 비교: `python -m unittest tests.test_fast_idle -v`. 합성 모델에서 일반 fixed-step `run(..., record_samples=False)`의 사건 목록·시간·최종 잔액·생산율과 비교. 28일은 **가상 게임 시간 지평**일 뿐 CPU 소요 시간, 실제 플레이 원본 인증, Shark 최적시간이 아니다.

현재 지원 범위를 벗어나면 자동으로 추정하지 않고 `ValueError`로 거부하며, 기존 `run`은 변경하지 않는다. 다음 개발: 실제 동적 경제 안전 판별, cap·오프라인 경계, 이벤트 발동 후 변하는 생산율·자동 구매·환생 스케줄링 및 차등 검증.
