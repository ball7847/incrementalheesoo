# 전체 기간 고정 틱 vs 안전 점프 동등성 검사

기존 `structural_parity_audit`는 비용 제한된 대표 prefix만 비교했다. `full_horizon_parity_audit`는 **하나의 동일한 합성 경제/정책에서 선언된 전 기간을 고정 틱과 안전 점프 양쪽으로 모두 실행**하며 이벤트, 체크포인트, 최종 상태, 각 구매·환생 기록, 모든 재화별 gross flow/보존식, 자동화 시도, 조건부 초기화 보존을 정확히 비교한다. **최대 고정 100,000번 평가** 초과 입력은 계산 전에 거절한다. 원본 게임 시간이나 사용자 Shark 현실 28일을 외삽하지 않는다.

```bash
python -m balance.full_horizon_parity_audit balance/examples/full-horizon-weeklong-parity.json
python -m unittest discover -s tests -p 'test_full_horizon_parity_audit.py' -v
```

내장 합성 예제: 10초 격자 × 604,800 게임초 = 60,480개 간격 + 초기 계산 한 번. 7회 매일 지정 환생, 3번째 환생 마일스톤, 이후 유료 레이어, 무료 자동화, 구매 발동 및 정확한 재화 회계를 **전체 7일에 걸쳐 두 계산기로 실제 대조**한다. `first_different_event_index`, `differing_fields`로 수치가 달라졌을 때 실패 내용을 남기며 실패를 자동 추천에 사용하지 않는다. 이 검증은 원본과의 동등성, 현실 플레이 7일, 전체 성장구조 완성을 보장하지 않는다.
