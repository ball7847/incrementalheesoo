# 자동화 속도 업그레이드 (합성 설계)

자동화 definition에 선택적으로 `speed_upgrade`를 선언한다: `cost`(재화별 최초 가격), `ratio`(level당 가격 배수 ≥1), `factor`(속도 주기 배수 0<f<1), `min_interval`(최소 주기 양수), `max_level`(1~64). 기존 자동화에는 영향이 없다.

`speed_upgrade_schedule: [{time,id}]`는 자동화 소유 후 수동으로 속도 강화를 구매하는 시각이다. 사용자 정책/게임 시각에 속하며 실제 구매 기록이 아니다. 강화 비용은 cost×ratio^level, 현재 재화가 >= 비용일 때 차감. 주기는 `max(min_interval, base_interval×factor^level)`을 고정틱으로 올림하여 적용한다. 강화 성공 시 활성 자동화의 다음 발동 시각을 해당 시점 기준으로 다시 계산한다. `tick_phase` 모드라면 업데이트된 주기의 위상으로 맞춘다. 기존 소유권을 reset으로 잃으면 강화 레벨 초기화, 소유권이 보존되면 강화도 유지한다.

구매 실패도 `automation_speed_blocked`로 관측하고, 횟수·보유 속도 레벨·주기 변경 이벤트를 보고한다. 자유 획득/유료 구매, 일괄 구매, 예약·자동 환생과 결합해 평가할 수 있다. 원본 Shark/AD의 실제 비용이나 interval 레벨 초기화 규칙을 복제했다는 주장은 하지 않는다.

검증: `python -m unittest discover -s tests -p 'test_automation_speed_upgrade.py' -v`. 가상 28게임일은 가속 계산만 수행하고 모든 고정틱 원본 대조로 승격하지 않는다.
