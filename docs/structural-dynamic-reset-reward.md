# 신규 환생 보상 공식: 재화 임계에 따른 정수 거듭제곱

`python -m balance.structural_scenario_cli balance/examples/structural-dynamic-reset-rewards.json`

합성 구조 reset은 기존 `reward_amount` 상수 보상 외에 아래처럼 사용자 정의 보상식만을 선택적으로 지원한다.

```json
"reward_formula": {
  "type": "floor_scaled_power",
  "source_currency": "ore",
  "divisor": "5",
  "power": 2,
  "minimum": "1"
}
```

효과는 `max(minimum, floor((PRE_RESET_SOURCE_BALANCE/divisor)^power))`이며 기존 reward currency에 누적된다. source currency는 해당 환생이 초기화하는 재화만 허용하며, divisor 양수, 정수 power=1~4, minimum은 0 이상의 정수로 고정한다. `reward_amount`와 혼용 금지. 구현은 먼저 정확한 원본 사전 상태를 읽고, 이후 초기화/보존 로직과 기존 보상 통화를 적용한다. 각 수치와 공식은 **합성 경제에서 사용자가 지정한 선택지**로, Shark/IMR/AD/TPT 등 실제 게임의 환생 보상 공식이라 주장하지 않는다.

정확성 시험: 5초째 Ore10 ⇒ floor((10/5)^2)=4 Core 획득, 10초째 두 번째 환생으로 Core8, 첫 Core 레이어 해금5초·마일스톤10초; 가속/고정 틱의 이벤트 및 상태 완전 동일. 수십 일 실제 플레이 또는 원본 prestige reward 복원은 미검증.
