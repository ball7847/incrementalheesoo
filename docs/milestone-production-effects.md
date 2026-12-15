# P2/P5/P6: 명시적 마일스톤 생산율 효과

기존 structure.milestones.<id>.effect의 flag_only 외에 다음 **가상 경제 한정** 효과를 지원한다.

```json
{"type":"production_multiplier", "currency":"ore", "factor":"2"}
```

- 조건을 충족한 마일스톤이 해당 고정틱 시작에 달성되면 해당 틱의 생산율 계산 이후부터 재화 생산에 ×factor가 적용된다.
- 같은 재화의 서로 다른 마일스톤 효과는 곱셈으로 중첩한다.
- reset_milestones로 마일스톤이 제거되면 다음 생산 계산부터 효과가 제거되고, 같은 조건을 다시 달성하면 다시 적용된다.
- multiplier는 양의 Decimal 문자열 또는 정수로만 입력하며 float/0/음수/알 수 없는 재화/임의 효과 스크립트는 거부한다.
- 기존 flag_only 마일스톤은 종전과 동일하게 성장효과가 없는 플래그다.

합성 예: ore 1/s, ore3 마일스톤 효과 ×2는 t=3에서 달성되어 6초 시점 ore9를 만든다. 효과가 없다면 ore6이다. 복수 2×3 마일스톤은 해당 구간 ore 6/s로 증가한다. 입력된 리셋 일정이 마일스톤을 제거하면 효과도 소멸한다.

이 해석은 새 가상 게임의 선언된 수치 연산 순서로서 원본 TPT/Shark 마일스톤의 실제 원본 계산 순서를 인증한 것이 아니다. 원본 게임의 layer/automation/reset 효과 및 동적 비선형 효과는 기존 전용 원본 검증 단계가 필요하다. 전체 원본 동등성/엄격 자동 밸런스 적격은 변경되지 않는다.

테스트: python -m unittest tests.test_milestone_production_effect -v; 전체 10개 CI 성공 후 병합.
