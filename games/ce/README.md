# Calculator Evolution 1.1.37 조사

기준은 공식 배포 HTML 1.1.37과 직접 참조하는 Singularity 패치 1.1.37.1이다. 런타임은 이 저장소의 증거 해시와 일치한 브라우저 JavaScript와 vendored decimal.js를 Node VM에서 읽는다. UI, 타이머, 저장소는 필요에 따라 테스트에서 제어하며 배포 파일을 재배포하지 않는다.

## 재현

저장소 루트에서 아래 명령을 실행한다. 원본 캐시는 기본적으로 저장소 밖의 `../work`에서 읽으며 `CE_SOURCE`로 경로를 변경할 수 있다. 캐시 재확보는 `python tools/fetch_evidence.py ce --directory ../work`를 사용한다.

```sh
node games/ce/extract.cjs
node --test games/ce/runtime.test.cjs
node games/ce/simulate.cjs 180 33
```

`inventory.json`은 식별한 후보 187개와 종류별 집계를, `records.json`은 비용·조건·수치·증거 경로의 정규화 자료를 담는다. 실제 분기는 일부 항목에서 참고 코드 확인이 더 필요하므로 전체 콘텐츠 수와 완료율은 미확정이다.

## 진행과 관계

```mermaid
flowchart LR
  Increment --> Number --> Mine --> Money
  Number --> Memory --> Digits
  Money --> CPU --> Increment
  Number --> Reboot --> RP --> Research --> CPU
  Money --> Quantum
  RP --> Quantum --> QL --> Qubit --> QuantumUpgrades
  QL --> Singularity --> SP --> Grid
  SP --> ProcessCapacity --> Grid
  Grid --> Mine
  Money --> Infinity --> IP --> CPU
```

- 저장 기본값은 Base 2, Digit 1, Number/Money/RP/QL/Qubit/SP/IP 0, CPU 계수 1, 프로그램 용량 1이다. 한 프로세스를 번갈아 사용해야 초기 Number 상승과 Money 생성이 가능하다.
- Reboot는 최고 Number로 RP를 지급하고 재구성한 상태에서 새 실행을 시작한다. Data Holder 등급 2/3은 유지 범위를 달리한다. Quantum은 Money와 RP의 두 조건을 동시에 보며, Quantum 36으로 한 번에 여러 Lab를 제작한다.
- Singularity 탭은 70 QL, 보상 실행은 80 QL이다. SP는 격자 강도 및 프로세스 한도에 영향을 준다. 도전 보상과 기록은 Quantum 및 격자 시스템과 연결된다.
- Infinity는 유한 Money 범위를 넘을 때 자동으로 시도한다. 현재 IP는 남은 잔액과 해당 실행 보상 중 큰 값으로 설정된다. IP Passive의 유지 조건은 완료 수, 도전 기록, 격자 배치에 각각 적용된다.
- 틱 호출은 탭 해금 → 최대 Digit → 업적 → Infinity → Singularity → Quantum → 프로그램 → 연구 순서다. 프로그램 내부는 Increment, Mine, Memory, Base, CPU 자동 구매, Overclock 분기를 순서대로 처리한다. Quantum 자동화는 월 타임스탬프가 아닌 틱 번호로 일부 분기를 엇갈리게 실행한다.

## 배포 코드에서 확인한 경계와 차이

| 사례 | 확인 결과 |
|---|---|
| Reboot 첫 RP 경계 | 수학적으로 Number 63,999,998이면 1이어야 하지만 원본 엔진의 분수 지수 및 floor 처리에서 0이다. 표본 63,999,999는 1이다. |
| Quantum 업그레이드 14 | 업그레이드 화면 정의는 Lab당 ×27, CPU 계산은 Lab당 ×9를 적용한다. 2 Lab에서 계산치 ×81을 확인했다. |
| Mine 업적 13/15 | 업적 13이 ×5와 ×10 두 분기를 모두 적용받는다. 화면상 업적 15의 ×10은 실제 생산식에서 업적 13 조건으로 연결된다. |
| Digit 상한 | 도전 1/7에서 20 적용 후 격자 보너스를 더한다. 최대 Digit 연구가 충분할 때 격자 +3이면 실제 최대치는 23이다. |
| CPU 일괄 구매 | 원본은 순차 합계가 아니라 탐색으로 찾은 최상위 레벨 가격 한 건을 차감한다. 순차 구매와 동일하다고 가정할 수 없다. |
| Infinity 보상 | 경과시간 6시간에 6 IP, 3시간에 9 IP. 0ms의 원본 수식은 Infinity를 반환한다. 정상 플레이에서 0ms에 진입 가능한지는 미검증이다. |

## 성장 실험 범위

`trajectory.json`은 빈 초기 상태에서 원본 수치 함수 및 틱 전이를 호출한 33ms 시뮬레이션이다. Time, Money, Number, Digits, CPU를 기록한다. Idle은 첫 cap에서 Mine으로 바꾼 뒤 방치한다. Manual은 Memory를 사용해 최대 Digit까지 늘린 후 Mine으로 전환한다. CPU-first는 같은 경로에서 CPU가 구매 가능해지면 즉시 산다. 정책 전환은 틱 단위이며 오프라인 및 프레스티지 정책은 적용하지 않는다. 후기 프레스티지와 연구·격자 조합의 전체 경로는 미검증이다.

CPU-first 구간에서 생산 +10%와 비용 −10%의 결합이 첫 CPU 구매를 129.822초에서 128.106초로 앞당겼다. 두 변화의 가산 예측과 실측 사이에는 99ms 차이가 있었다. [실험 결과](sensitivity.json)에 개별·결합 결과와 비교 통계를 담았으며 `node games/ce/sensitivity.cjs`로 재생성한다.

## CPU/Base 최초 구매의 저축 우선순위 실험 (2026-12-11)

[240초 원본 CPU/Base 5정책](../../reports/ce-cpu-base-purchase-order-240s-20261211.md) · [5개 고정 상태·이벤트](cpu-base-purchase-order-samples.json) · `node games/ce/cpu-base-purchase-order-probe.cjs --check`. CPU 우선 양쪽 최초 구매 136.983초, Base 우선 저축은 144.111초로 **7.128초 지연**. Base 자체는 Base 우선에서 134.574초로 CPU 우선 136.983초보다 먼저 산다. 이 차이는 정책이 먼저 사고 싶은 항목의 비용을 충분히 저축하기 전 다른 항목을 사지 않도록 명시해야 나타난다. 33ms 제어 프로그램 전환/실제 상점 구매는 원본이나 완전한 UI/후기/저장/사용자 반응 속도 미포함, M2 유지.

## Quantum Lab 이중 재화 경계 128개 원본 함수 실행 (2026-12-11)

[Money×Research Point×업그레이드36 총 128개 조건부 획득 함수 결과](../../reports/ce-quantum-two-currency-gates-20261211.md) · [고정 원본 JSON](quantum-two-currency-gates-samples.json) · `node games/ce/quantum-two-currency-gates.cjs --check`. 각각 64개 경우 중 20개에서 Lab 획득 가능, 1e120 Money + 1e13 RP는 업그레이드36 미보유1/보유3 Lab. 재화 주입 상태 E2/M1, 실제 Quantum 리셋·RP 수급 정상 경로/자동 밸런스 근거는 아님.


## 원본 Quantum 행동 보상 vs 단독 초기화 (2026-12-11)

[조건부 Money·RP 주입 상태에서 실제 quantum()/quantumReset() 대조](../../reports/ce-quantum-native-reset-20261211.md) · [4정책 전후 JSON](quantum-native-reset-samples.json) · `node games/ce/quantum-native-reset-probe.cjs --check`. `quantumReset()`만 호출하면 Money/RP 초기화·Lab0, 같은 재화에서 `quantum()`은 Lab1, q36+더 높은 기준에서 Lab3 지급. 정상 성장/플레이 도달은 미검증 M2/E3.

