# 신규 경제 행동(생산기·강화) 실제 구매 감사

`python -m balance.added_action_usage_audit balance/examples/added-action-usage-audit.json`

신규 액션 `actions`의 사용 여부를 **정책별 실제 구매 로그**에서 확인한다. 수동 구매는 액션 ID별 `manual_purchases`, 자동 구매는 자동화 ID별 `automatic_purchased_levels`를 원래의 target action에 연결한다. 환생 후 action level이 0으로 돌아가더라도 이미 발생한 구매를 0회로 오인하지 않는다. 수동과 자동을 동시에 합산할 수 있지만 정책별로 별도 기록한다.

기존 포트폴리오의 목표시간 판정과는 별도. 신규 행동이 구매되지 않은 후보는 시간이 맞더라도 `new_action_purchase_coverage=false`다. 반대로 구매됐다는 것만으로 **생산 효과·콘텐츠 가치·경제 효율**을 입증하지는 않는다. 신규 재화, 기존 액션의 수정은 아직 이 감사의 범위 밖이다. `structural_content_coverage`의 구조 객체 사용 감사와 독립적으로 실행한다.

원본 게임의 구매시각·현실 28일 완료시각을 재구성하거나 기존 게임을 수정하지 않는다.

검증: `python -m unittest discover -s tests -p 'test_added_action_usage_audit.py' -v`.
