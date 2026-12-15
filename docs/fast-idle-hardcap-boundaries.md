# P3 안전 가속: 일정 생산율 + 재화 하드캡

`balance.fast_idle.run_fast_idle`이 하드캡이 있는 **방치·고정 생산율·정확 Decimal** 경제를 추가 지원한다. 기존 `engine.run`의 핵심 사건 `hardcap`을 해당 정수 틱에서 한 번 발생시키고, 동시 마일스톤 해금은 원본 범용 엔진 순서대로 먼저 기록한다.

- 초기 잔액이 이미 cap이면 0시각 hardcap.
- cap보다 큰 해금 조건은 도달 불가이며 `cap_below_threshold` 진단.
- 복수 통화의 서로 다른 cap, 생산 정지·동시 사건·대표 6x3x4=72 조합과 기존 1틱 baseline을 비교.
- 입력 cap에 맞춰 `jump_to_next_event(..., caps=...)`를 사용하고 event boundary마다 확인한다.
- 잔액에 따라 생산율이 달라지는 `boost_by_balance`, 실제 효력이 있는 소프트캡, 자동 구매, 명시적 환생/보존, 복잡한 오프라인 시계는 여전히 고정틱 fallback 필요.

완전한 일반 원본 게임 시뮬레이터가 아니며, **가상의 일정 생산율 구간**을 사용자 지정 game-time horizon까지 빠르게 계산하는 개선이다. 28일은 사용자 Shark 실플레이의 28일을 재현한 것이 아니라 합성 게임 시간 계산 예제일 뿐이다.

테스트: `python -m unittest tests.test_fast_idle_hardcap -v`, 전체 기존 `tests.test_fast_idle` 및 Python CI 확인 후 병합. 원본 게임 전체 인증/엄격 자동 밸런스 적격 불변.
