# P4 — 현실시간/온라인 게임시계/오프라인 생산시간 명시적 분리

`balance.clock_policy.account_clock_sessions`는 순서 있는 session 목록으로 서로 다른 시간 축을 집계한다.

- `wall_elapsed_seconds`: 실제 현실 경과시간(online + offline + closed).
- `online_game_clock_seconds`: 사용자 입력 세션 중 online 상태로 선언한 시간.
- `offline_production_equivalent_seconds`: 오프라인 경과 × **명시적으로 입력한** 생산 배율 (선택적으로 개별 오프라인 세션 credit cap 적용).
- `manual_interaction_seconds`: 모든 online 세션에 수동 조작시간을 입력한 경우에만 합산. 하나라도 누락하면 `null`.
- `total_production_equivalent_seconds`: online시간과 offline 생산 환산시간의 합. **실제 게임초나 최적 엔딩 시간과 다른 계산 편의 지표**.

오프라인 생산 공식이 없는 게임이나 조건은 임의로 기본 배율을 만들지 않는다. 반드시 `production_multiplier`를 선언하고, 원본의 복잡한 offline cap/실행 순서·정밀도는 별도 검증해야 한다. 이 모듈은 원본 오프라인 동작을 구현한 것이 아니며, 구매/해금/자동화/환생 시간을 현실 시간으로 최적 추정하지 않는다.

사용자의 Shark Incremental 첫 엔딩까지 **현실 28일**이라는 관측값만으로 online 총시간·수동 조작시간·게임경제 환산시간을 추정할 수 없다. 테스트는 합성 예시를 통해 28일 현실시간과 1시간 온라인 진행이 다르게 집계됨을 확인한다. 사용자의 실제 상세 세션을 가정하는 것이 아니다.

테스트: `python -m unittest tests.test_clock_policy -v`.
