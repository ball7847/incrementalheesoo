# CE Quantum 이후 원본 60초 Qubit 적립 실험 (2026-12-11)

## 범위와 재현

고정 CE 1.1.37 원본 SHA-256 검증된 스크립트의 `quantum()` / `quantumReset()`, `calcAll(dt)`, `calcQuantum(dt)`, `calcQubitSpeed()`을 직접 호출했다. Money/RP/Quantum36은 처음에 조건부 주입하고, 그 이후 game 내부 상태 추가 주입 없이 60초를 실행했다. `Date.now()`는 정수 ms로 움직이며 VM UI는 대체한다. 이는 실제 처음부터 도달한 기록도 독립 브라우저도 아니다(M2/E3).

- [실험기](../games/ce/quantum-accrual-probe.cjs) / [고정 CI 요약](../games/ce/quantum-accrual-summary.json) / [실행 워크플로](../.github/workflows/ce-quantum-accrual.yml).
- [첫 관측 CI](https://github.com/ball7847/incrementalheesoo/actions/runs/48790463962)에서 원본 전체 `calcAll` 60초×(10/30Hz)×3조건 실행 성공. 6 정책의 총 틱 7200 = 600+1800+600+1800+600+1800.
- 후속 `--check`는 이벤트·정확한 잔액·생산률·업적 결과와 이전 CI 동결 요약을 비교한다. 결과가 달라지면 실패한다.

## 실제 원본 함수 관측

| 초기 조치 | 갱신 | 60초 후 Qubit | 60초 누적 progress | 첫 Qubit 획득 |
|---|---:|---:|---:|---:|
| 지급 없는 quantumReset | 10Hz | 0 | 0 | 미도달 |
| 지급 없는 quantumReset | 30Hz | 0 | 0 | 미도달 |
| 첫 quantum(), Lab1 | 10Hz | 5 | 432 | 0.300초 |
| 첫 quantum(), Lab1 | 30Hz | 5 | 432 | 0.300초 |
| Quantum36 quantum(), Lab3 | 10Hz | 12 | 1161792.9884309483843 | 0.100초(6개 일괄 획득) |
| Quantum36 quantum(), Lab3 | 30Hz | 12 | 1161792.988430948376 | 0.033초(5개 일괄 획득) |

- Lab1에서 Qubit 획득 타이밍(10Hz): 0.3, 1.2, 3.7, 11.2, 33.7초. 30Hz: 0.3, 1.133, 3.633, 11.133, 33.633초.
- Lab3은 30Hz 첫 틱에서 Qubit 5개, 10Hz 첫 틱에서 6개를 한 번에 획득한다. 동일한 60초 후 Qubit 12개지만 **첫 획득 이벤트의 양은 스케줄러에 의존**한다.
- 60초 Qubit progress의 관측 값은 각각 원본 반복 Decimal 연산의 문자열이다. `7.2×60=432`, `19363.216473849139657×60≈1161792.98843094838`이며, 집계된 Qubit 수는 `floor(log_3(progress+1))` 계열의 원본 변환 결과다. 게임의 추가 보정 함수가 후속 조건에서 작동할 수 있으므로 일반화 금지.
- Lab1 종료 업적 [15], Lab3 종료 업적 [15,16]이 실제 `calcAll`에서 관측됐다. 돈/RP/Number는 이 고정 케이스에서 0을 유지했다.

## 설계 활용과 한계

투자 보상의 수량 변화와 그 후 **이산화된 희소 재화의 획득 간격**을 구별해야 한다. 같은 60초 총 적립이더라도 틱 빈도는 첫 이벤트의 시각과 한 틱 내 보상 건수를 바꿀 수 있다. 원본 환생에서 얻은 Lab은 1/3이며 각 상태에 대해 60초 연속 함수를 호출해 M2를 보강했지만, Money/RP를 정상 수급한 기록, 실제 UI, 독립 브라우저, 추가 Quantum/Lab 구매, 오프라인과 저장 복구는 빠져 있다. 엄격한 자동 밸런싱 적격 및 M3는 여전히 0이다.
