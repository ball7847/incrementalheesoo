# 신규 재화 실사용 검수

합성 정책 내 신규 재화의 **양의 실제 유입**(하드캡 후 잔액에 더해진 production 또는 reset reward)과 **양의 실제 구매 소비**(수동/자동 액션, 레이어, 자동화, 속도 업그레이드)가 **동일 정책에서 모두 관측**됐는지 판정한다. 최초 보유액, 초기화 때 소멸한 잔액, 실제 소비되지 않은 선언된 가격은 근거가 아니다.

재현:
```bash
python -m balance.added_currency_flow_audit balance/examples/added-currency-flow-audit.json
python -m balance.structural_design_review balance/examples/added-currency-flow-audit.json
python -m unittest discover -s tests -p 'test_added_currency_flow_audit.py' -v
```

`structural_design_review` 종합 검수는 기존 목표시간·구조 객체 실행·신규 액션 구매·정적 순환/재실행에 **신규 재화 생산/구매 소비** 교집합을 추가한다. 최상위 명세의 기존 재화 변경은 판정 대상 아님. 새 재화의 경제적 효용, 유입/유출 최적화, 무용한 콘텐츠 제거, 원본 전체 게임 재현, 사용자 승인·적용은 인증하지 않는다.
