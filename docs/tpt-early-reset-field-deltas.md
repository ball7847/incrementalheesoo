# TPT 1.3.1 초기 8계층 원본 VM: 24개 환생 시나리오의 필드 변화 행렬

`python -m balance.tpt_reset_field_deltas --output /tmp/tpt-reset-field-deltas.json`

기존 원본 SHA 고정 `games/tpt/early-integrated-rowreset-samples.json`의 **4 resetter × 6 조건벡터 = 24 시나리오**, 대상 계층 8개, 계층별 상태 필드 13개를 비교한다.

- 24 × 8 = 192 layer-state 쌍.
- 192 × 13 = 2,496 before/after 필드 비교.
- 8 × 13 = 104 계층/필드 집계 항목.
- 기존 기록에서 `activeChallenge`는 192쌍 모두 값 변화, `points`와 `spentOnBuyables`은 각각 162쌍 값 변화. 숫자는 제공된 24개 원본 VM 전후 기록을 동일성 판정하여 도출한다.

각 레이어/필드의 `observed_changes`·`observed_equal_values` 및 `always_equal_in_sample`/`mixed_across_sample`/`always_changed_in_sample`으로 분류한다. **값이 같다고 원본 규칙상 반드시 보존된 것은 아니다.** 초기값과 같거나 다른 callback이 동일하게 다시 썼을 수도 있다. 값이 달라도 실제 리셋 외의 `rowReset` 부수효과일 수 있다.

각 상태에는 source `doReset` 원본 함수 행과 SHA 및 원본 VM의 실제 호출 리스트를 연결한다. 자동 변환된 엔진 보존 규칙이 아니며, 원본 버전의 현재 웹 배포를 새로 다운로드하거나 재실행하지는 않았다. 진입 가능한 정상 플레이 경로, 28개 전체 계층의 최종 저장 상태, 수치 엔진 호환 등은 별도 검증 대상이다. E4/M3 및 자동 밸런싱 적격을 상승시키지 않는다.

후속: 조건 벡터를 추가한 원본 직접 실행으로 **값 변화 대조의 원인 함수**를 분리하고, 명시적으로 확인된 조건만 P2 보존 행렬로 번역. 테스트 `python -m unittest tests.test_tpt_reset_field_deltas -v`.
