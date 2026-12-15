# 자동화 실행 횟수와 실제 수동 조작 절감량 분리

이전 합성 자동화 런타임은 자동구매 성공 수를 그대로 `automation_manual_actions_replaced`라고 표시했다. 실제 사람이 해당 구매를 하나씩 클릭했는지, 방치했는지, 자동 구매했는지 관측하지 않았으므로 이 표현은 근거 없는 절감 주장이다.

- `executed_actions`: 자동화별 실제 가상 시뮬레이터 자동구매 성공 횟수.
- `automatic_actions_executed_total`: `executed_actions` 항목의 합계.
- `automation_manual_actions_replaced`: 관측되지 않은 실제 수동 구매 대체 횟수이므로 **null**.
- `manual_replacement_proven`: **false**.
- `manual_attempts`, `manual_purchases`: 입력한 가상의 수동 스케줄에서 시도·실행한 횟수. 실제 사람의 조작시간이 아니다.

가상 4정책 비교 결과에서도 입력된 스케줄이 다른 정책에서도 동일한 인간 행동으로 유지됐다는 실증이 없으면 사람의 클릭 절약/시간 절약을 추론하지 않는다. `human_clicks_saved` 및 `observed_manual_input_seconds`는 계속 null로 둔다.

이 변경은 기존 키의 값 의미를 **미확인(null)**으로 바로잡는 것이므로, 자동 구매 횟수를 얻으려면 새로운 `automatic_actions_executed_total` 또는 기존 `executed_actions`를 사용해야 한다. 자동화 이벤트 자체의 시각·재화·레벨 계산은 바꾸지 않는다.

테스트: 기존 자동화 라이프사이클 2회 실행 시 자동구매 2건은 확인하지만 사람의 구매를 2건 대체했다는 결론은 내지 않음. 전체 GitHub CI 10/10 성공 후 병합.
