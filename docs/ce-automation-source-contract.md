# CE 1.1.37-web 원본 자동화 8건 — 공통 엔진 매핑 전 계약

`python -m balance.ce_automation_contract --output /tmp/ce-automation-contract.json`

기존 원본 인벤토리 `games/ce/records.json`과 각 항목 소스 SHA·locator를 기준으로 자동화 8개를 추출한다. 외부 소스를 다시 내려받아 실행하는 검증이 아니라 **저장된 원본 근거의 의미를 보수적으로 정리한 자료**다.

| ID | 원본 기능명 | 기록된 기본 Qubit capacity 비용 |
|---|---|---:|
| 51 | Automate 1 | 1 |
| 52 | Automate 2 | 4 |
| 53 | Automate 3 | 10 |
| 54 | Automate 4 | 17 |
| 55 | Automate 5 | 26 |
| 56 | Automate 6 | 86 |
| 57 | Automate 7 | 4000 |

이 7개는 `scripts/progress/quantum.js`의 원본 자료에 기반하며 challenge 3/7 비용 ×2 기록이 있다. **비용은 단순 Qubit 잔액 차감이 아니라 capacity 사용량 집계 방식**으로 기록되어 있다. 따라서 현재 범용 자동화의 `cost` 차감 방식에 그대로 옮기면 잘못된 계산이다.

나머지 `ce/program/5`는 `Auto_Upgrader.exe`. 기록상 `shopBought[3] ≥1`에서 활성화되며 활성 틱마다 CPU 업그레이드 구매 효과가 있다. 실제 발동 주기·우선순위·오프라인·해금 시각은 이 인벤토리로 확인할 수 없어 **null/미확인**으로 둔다.

**다음 단계:** 원본 `shopBuy`, `getQuantumUpgradeCost`, `calcProgram`의 실제 분기·구매 가능 조건·capacity 점유·자동화 토글/틱 순서를 고정 배포 SHA로 교차 검증. 해당 검증 전 원본 CE의 자동 구매를 범용 모델이 지원한다고 표시하지 않는다.
