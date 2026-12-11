# Calculator Evolution Quantum Lab Money·Research Point 원본 경계 (2026-12-11)

## 원본과 한계

CE 공식 배포 1.1.37의 SHA-256 검증 스크립트 `scripts/progress/quantum.js` 및 의존성에 있는 실제 `calcQuantumLabGain()`을 Node VM에서 실행했다. [재현 코드](../games/ce/quantum-two-currency-gates.cjs) · [128개 결과 JSON](../games/ce/quantum-two-currency-gates-samples.json).

Money 8개 × Research Point 8개 × Quantum 업그레이드 36 미보유/보유 2개 조건을 조합했다. 원본 시작 상태에서 재화를 벌어 획득한 것이 아니라 해당 두 재화와 업그레이드 배열을 **상태 주입**한 비용·보상 getter 호출이다. 실제 `quantumReset()`, Reboot 이후 정상 성장, UI, 저장, Quantum 발생 시간은 시험하지 않았다. **E2/M1**·`automatic_balance_ready=false`·정상 브라우저 미검증을 유지한다.

## 주요 결과

| Money | Research Point | 업그레이드 36 미보유 Lab 획득 | 업그레이드 36 보유 |
|---|---|---:|---:|
| 1e100 | 9e10 | 0 | 0 |
| 1e100 | 1e11 | 1 | 1 |
| 1e120 | 9e10 | 0 | 0 |
| 1e120 | 1e11 | 1 | 1 |
| 1e120 | 1e13 | 1 | **3** |
| 1e140 | 1e20 | 1 | **3** |

기존 단위 경계 1e100/1e11, q36의 대량 Lab 획득과 교차 대조했다. 각 업그레이드 변형에서 64개 경우 중 **20개**가 실제 Lab 획득 값 1 이상을 반환했다.

본 실험으로 검증된 것은 **필수 두 재화와 획득 수량의 동시 판정**이다. 모든 Quantum 관련 실행 조건의 전수 목록이나 업그레이드 36의 정상 구매·해금 조건은 미검증이다.

## 게임 밸런싱 관점

다중 재화 해금의 목표시간은 한 재화의 생산속도만으로 결정되지 않는다. 둘 중 부족한 자원의 누적·지출 정책이 최초 구매 시점을 제한할 수 있고, 같은 조건을 통과하더라도 대량 구매 특성이 보상 수량을 바꿀 수 있다.

이는 **원본 구간에서 실제로 언제 두 재화가 쌓이는지**에 대한 예측이 아니라, 도달 후 판정 경계에 대한 원본 증거다. 향후 CE 최초 Reboot→RP 생산/연구→Money 축적→Quantum Lab 실제 구매/리셋 경로를 동일 초기 조건에서 연속 실행·참조 대조해야 M3 진척을 논의할 수 있다.

## 재현

```sh
python tools/fetch_evidence.py ce --directory ../work
node games/ce/quantum-two-currency-gates.cjs --check
```

기존 CE 240초 CPU/Base 실험과 출발 상태·재화 범위가 달라 두 결과를 같은 시간축이나 정책 비교로 합산하지 않는다. 기존 성장 구간 14개 및 72정책, M3=0/자동 밸런스 적격0 유지.
