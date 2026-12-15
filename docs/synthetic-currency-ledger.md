# 합성 재화 흐름 원장

`run_automation_lifecycle(...)`의 `currency_ledger`는 각 재화에 대해 `produced`, `spent_manual`, `spent_automatic`, `spent_layer`, `spent_automation`, `spent_speed`, `reset_reward`, `reset_wiped`를 기록한다. `produced`는 **하드캡을 적용하고 실제 잔액에 더해진 양**이며 상한에 막혀 버려진 잠재 생산량이 아니다. `reset_wiped`는 소비가 아닌 초기화 손실이다. `reset_reward`는 명시적으로 보존되는 보상 재화 증가량이다. 다른 명세의 자동화 무비용 구매(`spending:none`)는 구매 수준만 증가하고 소비는 0이다.

동일 명세·정책에서 고정 틱과 보수적 점프의 원장이 일치하는지 회귀테스트한다. 원장은 합성 런타임의 흐름이지 원본 실제 게임의 원장이 아니다. 현재 전체 플레이 시간 인증, 신규 재화 소비 정책의 최적성, 사용자 게임 자동 변경에 관한 주장은 없다.
