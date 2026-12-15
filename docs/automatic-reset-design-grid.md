# 자동 환생 성장구조 통합 설계

`python -m balance.structural_candidate_grid balance/examples/automatic-reset-design-grid.json --output /tmp/auto-reset-design.json`

정책의 선택 필드 automatic_reset_policy를 기존 후보 평가기에 전달한다. 기존 reset_cycle은 예약 환생 간격을 그대로 의미한다. automatic_reset_cycle은 자동 환생 간격, any_reset_cycle은 두 종류의 통합 시간순 간격이다. automatic_reset/any_reset은 N번째 사건 시각. softcap 목표도 기존 runtime 사건과 연결한다.

예제는 ore→core→essence 3단계 재화 및 2개 레이어 게이트, 두 정책(최소 환생 간격 1초/12초), 2개 환생 조건 후보를 평가한다. 가상의 설계용 검증 시나리오로 원본 게임이 아니다. 정책 자체의 탐색과 원본 자동 환생 인증은 미지원. 누락된 후보 전용 환생 정의는 기존 ineligible_missing_scheduled_content 상태로 보고하며 실제 실행하지 않는다. 기존 예약 환생 목표의 의미는 유지한다.
