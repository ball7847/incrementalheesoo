# 자동화 속도 설계 포트폴리오

`python -m balance.structural_candidate_grid balance/examples/automatic-speed-design-grid.json --output /tmp/speed-design.json`

정책별 명시적 `speed_upgrade_schedule`을 포트폴리오/후보 그리드에 연결한다. speed_purchase는 구매 정책의 주어진 입력으로만 간주하고, 게임 초 단위 목표 `automation_speed_upgrade`로 구체적인 구매 시점과 조건을 비교한다. 후보에만 존재하는 속도 강화가 기준안에 없다면 해당 정책은 ineligible_missing_scheduled_content로 판정하며 삭제하거나 시간을 앞당기지 않는다. 지출, 발생 이벤트, 속도 레벨/실행 횟수와 종단 재화를 비교한다. 스케줄 자체를 자동 최적화한 것은 아니다.

이 예제는 원본 게임이 아닌 가상의 기본 생산 재화 및 무료 자동 구매기 조합이다. 고정/고속 틱 비교, 후보별 상이한 속도 감소계수 및 기준안 결손을 테스트한다.
