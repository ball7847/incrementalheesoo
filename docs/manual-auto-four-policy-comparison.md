# P4: 가상 게임에서 명시적 수동/자동/복합 정책 A/B/C 비교

동일 경제·시간·환생 계획을 복사하여 다음 네 정책을 실행한다: passive(구매 안함), manual_only(입력된 수동 구매 시도만), automation_only(자동화만), manual_and_automation(둘 다).

입력: economy, structure, duration, step, manual_action_schedule 필수. reset_schedule, max_ticks, max_evaluations 선택.

출력: 각 정책의 재화·생산기 레벨, 최초 마일스톤/자동화/환생 사건 시각, 수동 시도·성공 건수, 자동화 구매 성공 건수, 가속 평가 횟수. manual_only를 기준으로 다른 정책의 재화/레벨 차이를 구한다.

원본 사용자 플레이의 클릭 기록이 없다면 실제 인간의 조작시간은 null. 입력된 가상 클릭 수가 줄어든 것을 실제 조작시간 절약으로 표현하지 않는다. 정확히 같은 정책에서 자동화만 추가한 것이 아닐 수도 있으므로 네 정책은 단순 인과적 최적화 실험이 아니라 비교 시나리오다.

일부 정책에서 예약 환생의 실제 선행 조건을 충족하지 못하면 `ineligible_scheduled_prestige` 상태로 명시하여 비교값을 null로 반환한다. 미확인 환생을 자동 성공시켜 거짓 결과를 만들지 않는다. 기타 미지원 모델·입력 실패는 ValueError로 거부한다.

실행: python -m balance.manual_automation_policy_compare scenario.json --output policies.json. scenario.json은 구조/경제와 수동 시간 일정을 모두 선언한 JSON이다.

테스트: python -m unittest tests.test_manual_automation_policy_compare -v. 원본 6게임 패리티/인간 수동 플레이 실측 인증 및 자동 밸런스 적격은 불변.
