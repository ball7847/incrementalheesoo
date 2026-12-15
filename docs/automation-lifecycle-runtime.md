# P5 시제품: 자동화 생명주기와 실제 자동구매 (가상 경제)

`balance.automation_lifecycle_runtime.run_automation_lifecycle`는 P2 구조적 모델과 기존 범용 생산/가격 계산을 연결한다.

각 틱 순서: (1) 충족된 마일스톤·레이어 연쇄 해금 (2) 자동화 해금 이벤트 (3) 비용 충분하면 자동화 구매 (4) 구매 후 명시적 활성 이벤트 (5) 활성 시각 + interval부터 자동 구매 시도 (6) 경제 생산.

시간별로 `automation_unlock`, `automation_purchase`, `automation_activation`, `automatic_action`을 **구분**한다. 미지급 또는 목표 행동 최대 레벨 달성 시 발동을 시도하더라도 실제 구매는 발생하지 않고 횟수만 기록한다. `automation_manual_actions_replaced`는 같은 실행을 사용자가 수동으로 했다고 가정할 때의 **단순 행위 횟수 대응값**이며 인간 조작시간이나 원본 대비 절감량을 검증한 수치는 아니다.

지원: `purchase_action` 한 종류, 정수 고정틱에 맞는 자동화 주기, 기존 `engine.cost`의 증가 가격, `engine.production`의 행동 레벨 생산량 변화, 상태 선행 조건으로 열리는 구조적 플래그/레이어.

**제한:** 환생/연쇄 초기화, 오프라인, 수치 cap/softcap, 잔액 의존 배율, 원본 게임의 실제 자동화 발동·토글/업그레이드 비용 모델은 아직 미지원. 제한을 만날 때 거부하며, 10만 틱/10만 이벤트 예산으로 제한한다. 자동화 구조/기본 경제 입력은 검증된 `build_structure`/`build_model`로 생성한다. 추출한 CE Qubit capacity 구매 규칙을 일반 재화 차감으로 취급하면 안 된다.

검증: `python -m unittest tests.test_automation_lifecycle_runtime -v`. 원본 E4/M3 및 자동 밸런스 적격 상승 없음. 다음 단계: 독립 수동 정책과의 정책별 시간/조작 차이 비교, 동적 이벤트 경계의 안전한 점프/폴백, 실제 6게임 원본 대표 자동화 대조.
