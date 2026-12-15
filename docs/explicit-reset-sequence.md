# P6 시제품 — 명시적 순서의 다중 리셋 연쇄

`balance.reset_sequence.apply_explicit_reset_sequence(structure, state, reset_order)`는 P2 구조 상태 전이의 리셋들을 **사용자가 지정한 순서대로** 적용하고, 각 단계의 재화·레벨·마일스톤·레이어·활성 자동화·누적 환생 횟수를 기록한다.

예: 하위 리셋이 ore→core 보상, 상위 리셋이 core→gem 보상인 가상 경제에서 `[lower,upper]`와 `[upper,lower]`는 최종 보유 core가 다를 수 있다. 각 리셋의 보존 조건은 수행 **직전 상태**에서 평가하므로 순서에 따라 조건부 유지도 달라질 수 있다.

안전성: 리셋 순서 자동 추론 금지, 순서의 원본 소스 검증 없음, 반복 ID 한 체인 내 거부, 최대 길이 예산, 중간 실패 시 외부 원본 상태는 불변. 게임 경제의 실제 시간/자동 환생/복합 효과나 원본 상위 레이어 cascade를 자동 실행하지 않는다. 결과의 `source_game_order_verified=false`를 유지한다.

테스트: `python -m unittest tests.test_reset_sequence -v`. 실제 6게임에서 원본 리셋 연쇄 함수·조건·보존이 확인되면 이 형태에 맞는지 먼저 검사한다. 보존 실패/미지원 규칙은 임의 보정하지 않는다.
