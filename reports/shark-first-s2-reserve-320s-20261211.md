# Shark 최초 s2 구매에 도달하는 s1 중단 정책 — 원본 VM 320초 (2026-12-11)

## 소스·실험 계약

- 공식 Shark Incremental SHA [7c4003568bc62e070cb35e612674efce9ee2ef90](https://github.com/MrRedShark77/shark-incremental/tree/7c4003568bc62e070cb35e612674efce9ee2ef90).
- [원본 실행 코드](../games/shark/first-s2-reserve-320s-10hz-probe.cjs), [고정 JSON 3정책·99개 체크포인트](../games/shark/first-s2-reserve-320s-10hz-samples.json), [240초 기준선](shark-first-s2-investment-240s-20261211.md), [원본 s2 해금 상태 22개](shark-first-prestige-dependency-20261211.md).
- 고정된 원본 VM의 신선한 최초 상태에서 original getPlayerData/updateTemp/calc/upgradeShark/buySharkUpgrade(s1/s2)/RESETS.prestige.require를 실행.
- **실험적 10Hz 틱(0.1초), 320 게임초, 각 틱 Shark 레벨 1회 + 조건부 s1 1회 + s2 최초 1회**. 원본 전체 브라우저 30FPS·실제 이용자 행동/자동화/오프라인 진행을 대체하지 않는다.
- 출발 상태 `game_initialization`, 증거 E2, 성장 모형 M2. 독립 브라우저 참조 비교 없음. `automatic_balance_ready=false`.

## 결과: 첫 Lv.7 및 실제 s2 구매

| 정책 | 첫 Lv.6 | 첫 Lv.7 | 첫 s2 구매 | 종료 레벨 | 종료 s1 | 종료 Fish/s |
|---|---:|---:|---:|---:|---:|---:|
| s1 계속 구매 | 192.0초 | 미도달 | 미도달 | Lv.6 | 89 | 약 34,560 |
| **120초부터 s1 중단, 저축** | 128.2초 | **170.2초** | **188.2초** | Lv.9 | 61 | 약 10,983,114 |
| 240초부터 s1 중단, 저축 | 192.0초 | 270.7초 | 284.2초 | Lv.9 | 82 | 약 14,703,201 |

원본 구매 함수에서 **s2 구매를 실제 성공시킨 첫 시간**은 각각 188.2초와 284.2초였다. 120초에 s1 투자를 중지하면 240초에 중지하는 정책보다 첫 s2 구매가 **96초** 빨랐다.

```text
284.2 - 188.2 = 96.0초
96.0 / 284.2 * 100 ≈ 33.78% (240초 중단 정책 대비)
```

이는 선택된 10Hz 정책 중 두 시나리오에서의 차이이며 모든 구매·환생 경로의 최적성을 증명하지 않는다.

## 성장 효율의 상충관계

320초 종료 시 s1을 120초에 중단한 정책은 Fish 잔고 **993,166,152.3965**, s1을 240초에 중단한 정책은 **72,288,333.7404**였다. 반면 종료 시점 Fish/s는 늦게 중단한 쪽이 **14,703,201**으로, 일찍 중단한 쪽의 **10,983,114**보다 높았다. 정책 간 s1 강화 레벨이 61 대 82로 다르기 때문이다.

따라서 **첫 s2 구매를 가장 빨리 달성한 전략**과 **종료 시점의 순간 생산량이 높은 전략**은 동일하지 않다. 구간을 달리하면 구매 비용 회수 및 후기 결과도 바뀔 수 있다.

## 원본 일치 검증과 시간축 주의

기존 10Hz·240초 기준선과 이번 320초 실험의 240초 체크포인트를 다음 두 정책에서 **전체 객체 동일성**으로 검증했다.

- s1을 계속 구매한 정책
- 240초까지 s1을 구매하고, 이후 저축하는 정책

두 정책은 240초까지 원본 구매·생산 분기가 동일하다. 그러나 10Hz와 이전 30FPS·120초 원본 모델은 Fish 잔고가 달라 독립 정상 플레이 참고 기준으로 사용할 수 없다. [240초 보고서](shark-first-s2-investment-240s-20261211.md)에는 120초 Fish 잔고 차이 **54.8385%**를 수치로 명시했다.

320초 종료 후 세 정책 모두 **첫 Prestige 누적 Fish 1e36 미도달**이다. 현재 결과는 Lv.7 및 s2 첫 구매까지 확인된 M2 부분 구간이며, 실제 플레이어의 첫 환생 시간이나 환생 후 복귀 시간을 제공하지 않는다.

## 다음 분석 단계

1. 10Hz 정책의 실제 s2 구매 효과가 나타난 후 **Shark Lv.15 및 s3** 해금에 도달하는 원본 연속 구간을 확보한다.
2. 30FPS 원본 시간축과 10Hz 정책의 **동일 구매 입력/시간 조작** 조건을 분리하고, 기존 120초 차이를 정상 플레이와 대조해 설명한다.
3. 초반 s1 구매 정지 정책을 사용자 게임 설계에 그대로 복사하지 않는다. 원본에서의 구조적 패턴(재투자와 저축·목표 해금 간 상충)을 검증된 다른 경제 구조에 적용할지 별도 판단한다.

재현 명령:

```sh
node games/shark/first-s2-240s-10hz-probe.cjs --check
node games/shark/first-s2-reserve-320s-10hz-probe.cjs --check
node --expose-internals growth-models/build_registry.cjs --check
python growth-models/compare_policies.py --check
python -m unittest discover -s tests -v
```
