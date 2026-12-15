# P2 확장 — 명시적 초기화·조건부 보존 행렬

가상 경제 `balance.structural_lifecycle`의 reset 객체에 다음 선택 필드를 추가했다. **기본 동작은 기존대로 유지**한다. 명시하지 않은 마일스톤·레이어·자동화는 초기화하지 않는다.

| 초기화 대상 | 리스트 | 사전 상태 기준 보존 조건 |
|---|---|---|
| 재화 | `reset_currencies` | `preserve_if` |
| 강화/행동 레벨 | `reset_actions` | `preserve_actions_if` |
| 마일스톤 | `reset_milestones` | `preserve_milestones_if` |
| 레이어 해금 | `reset_layers` | `preserve_layers_if` |
| 자동화 구매/활성 상태 | `reset_automations` | `preserve_automations_if` |

각 조건은 이미 지원하는 재화 보유/행동레벨/마일스톤/환생 횟수/레이어 해금 AND 조건이다. 반드시 **초기화 직전 상태**를 보고 보존 여부를 정한다. 초기화된 자동화는 구매·활성 상태가 함께 사라진다. 보존된 자동화는 구매·활성 상태가 그대로 유지된다. 다른 자동화의 상태와 재화는 해당 reset 범위에 포함되지 않으면 그대로 유지된다. 환생 보상은 기존대로 선언된 보상 재화에 정액 추가, 해당 재화는 reset 대상과 겹칠 수 없다.

기본 `reset_actions`의 추가 보존 조건은 첫 리셋 후 재투자 완료/반복 환생에서 다른 결과를 낼 수 있다. 실제 원본 게임의 연쇄 리셋·마일스톤 보존 조건이 이 형태와 맞는지는 P1 원본 함수 검증 후 매핑한다. 원본 게임의 실제 규칙을 새로 확정하거나 자동화 실행을 이 모듈에 통합하지 않았다.

테스트: `python -m unittest tests.test_reset_preservation_matrix -v`. 기존 `test_structural_lifecycle`와 전체 Python CI도 회귀 확인. 전체 게임 동등성/자동밸런스 적격 변화 없음.
