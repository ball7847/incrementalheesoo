# 자동화 속도 구매 시점의 제한적 정책 탐색

`python -m balance.automation_speed_policy_search balance/examples/automation-speed-policy-search.json --output /tmp/speed-policy.json`

사용자가 정한 대표 구매 시각(또는 null=미구매) 최대12개만 같은 초기 상태·정책에서 비교한다. 목표는 특정 사건의 N번째 시각과 허용 오차이며, 목표 적격 후보만 시간 오차 최소화/최종 재화 최대화의 Pareto에 진입한다. 미관측 목표는 0초로 취급하지 않는다. 구매 불발은 명시적으로 표시. 구매 시점 탐색은 실제 게임에서 모든 구매 시간을 추적하는 작업이 아니며 원본 최초 해금 시각으로 주장하지 않는다.

입력 예시 ore 생산, 유료 속도 강화 2초/4초/6초/미구매, 목표 자동 실행 2번째 6초. 테스트는 정책 및 합성 fixed↔hybrid 대조, 목표 미도달, 미구매 추천 구분, 자원 예산 거부를 포함한다.
