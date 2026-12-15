# P5 자동화 도입 전/후 시나리오 비교 (가상 경제 전용)

`python -m balance.automation_policy_compare balance/examples/automation-lifecycle-two-policy.json --output /tmp/automation-policies.json`

입력: `economy`(기존 범용 경제), `structure`(P2 자동화/레이어/마일스톤), `duration`, `step`. 동일한 초기 상태와 고정 틱을 가진 두 정책을 실행한다.

- `without_automation`: 자동화 구매/활성 없이 방치하며 관측. **직접 구매하는 인간 플레이의 대조군은 아님**.
- `with_automation`: 조건 해금 후 잔액이 충분하면 자동화 구매, 활성화 후 주기마다 지정 행동 구매.
- 각 자동화의 `unlock_at`, `purchase_at`, `activation_at`, `first_effect_at`를 각각 반환. 관측되지 않았으면 `null`.
- 종단 잔액·생산율·생산기 레벨의 with-minus-without 차이, 실제 수행된 자동 구매 수, 효과 미발생 경고 제공.
- 실제 수동 플레이 기록이 없으므로 인간의 조작 절감량/시간은 `null`; 최적 전략 또는 원본 6게임 검증으로 주장하지 않음.

초기 제한: 고정 틱 최대 10만, 정적 경제/자동구매만 지원, 리셋/오프라인/동적 비선형 규칙은 명시적 거부. 기존 `build_model`·`build_structure`를 통한 입력 검증. 사용자 목표시간 역산·신규 자동화 후보 탐색은 후속 P5/P7 단계.

검증: `python -m unittest tests.test_automation_policy_compare -v`.
