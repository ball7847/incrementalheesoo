# CE Quantum 자동화: Qubit capacity 사용량 실험

`balance.ce_capacity_allocation.allocate_ce_automation_capacity`는 저장된 원본 CE 1.1.37 자동화 비용 7건으로 **단순 잔액 차감이 아닌 capacity 점유 계산**을 실험한다.

예: capacity 15, 자동화 51·52·53의 기본 점유량 1+4+10=15. 자동화 54는 추가 요구량17이라 이 capacity에서 불가능하다. Challenge 3/7에서 원본 레코드상의 비용 ×2를 별도 적용한다.

검증 수준을 구분한다. 이 계산이 아는 것은 **원본에 기록된 capacity 비용 숫자와 challenge 비용 조건**이다. 게임 내 실제 해금·선행 조건, 보유 Qubit과 cap의 관계, 구매 실행 순서/토글, 보존/초기화, 최초 해금시간은 재검증되지 않았다. 따라서 실제 게임 구매 가능을 뜻하는 필드에는 `null`을 반환하고, 계산 필드는 `affordable_under_capacity_only`로 표기한다.

원본 자료: `games/ce/records.json` → `ce/quantum/51..57`, `scripts/progress/quantum.js`의 SHA/locator 및 `balance.ce_automation_contract`. 원본 브라우저 새 실행/전체 게임 적격 판정 없음. 일반 경제의 구매 `cost` 차감과 이 capacity 방식은 구현상 서로 다른 비용 정책으로 유지해야 한다.

테스트: `python -m unittest tests.test_ce_capacity_allocation -v`.
