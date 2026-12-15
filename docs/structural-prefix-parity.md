# 안전한 대표 구간 고정 틱/가속 비교

`python -m balance.structural_parity_audit balance/examples/structural-prefix-parity.json --output /tmp/parity.json`

원본의 모든 구매시각을 재현하는 대신 합성 시나리오에서 유의미한 대표 prefix를 선택한다. 각 prefix에서 **동일 초기 상태**로 시작해 예약 구매·환생·검증 체크포인트를 해당 시각까지만 자르고 fixed/accelerated를 각각 실행한다. 이벤트 타임라인, 최종 상태, 환생 횟수, 자동·수동 구매·실행 횟수 등을 엄격한 자료형 비교한다.

최대 8개 prefix, 비교에 사용된 fixed tick 총합 25000. 28일을 요청하더라도 28일 전체 고정 틱으로 강행하지 않는다. full_horizon_checked는 가장 긴 prefix가 원래 horizon과 같을 때만 true. 비교 실패 시 결과에서 차이별 양측 상태를 투명하게 반환한다. 동일 합성 모델 검증이며 원본 6게임 패리티, 실제 인간시간, 전체 게임 안정성, 모든 장기 시간 구간의 정확성을 인증하지 않는다.

검증: python -m unittest discover -s tests -p 'test_structural_parity_audit.py' -v.
