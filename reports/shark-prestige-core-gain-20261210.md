# Shark Prestige / Core 보상 곡선 원본 실행 표본

- 기준: `MrRedShark77/shark-incremental@7c4003568bc62e070cb35e612674efce9ee2ef90`, 저장 형식 3.
- 원본: [currency.js](https://github.com/MrRedShark77/shark-incremental/blob/7c4003568bc62e070cb35e612674efce9ee2ef90/js/modules/currency.js), [resets.js](https://github.com/MrRedShark77/shark-incremental/blob/7c4003568bc62e070cb35e612674efce9ee2ef90/js/features/resets.js).
- 58개 격리 표본. Prestige: 누적 Fish 지수 16개 × 상태 3종 = **48개**. Core: 누적 Prestige 지수 10개 × 상태 1종 = **10개**.
- [표본 전체](../games/shark/prestige-core-gain-samples.json) · [재실행](../games/shark/prestige-core-gain-probe.cjs) (`--check`). 증거 출처는 고정 배포 파일의 SHA-256 검사를 통과한 Node VM 실행이다.

## 원본 보상 관측값

`1eX`는 해당 재화 누적량이 10^X인 주입 상태를 뜻한다.

| 누적 Fish | 기본 Prestige | 연구 p4를 가진 상태 | Shark Lv.20 상태 |
|---:|---:|---:|---:|
| 1e35 | 0 | 0 | 0 |
| 1e36 | 1 | 1 | 1 |
| 1e38 | 5 | 6 | 6 |
| 1e40 | 17 | 26 | 21 |
| 1e45 | 145 | 353 | 181 |
| 1e50 | 746 | 2,719 | 933 |
| 1e60 | 10,000 | 74,661 | 12,500 |
| 1e100 | 11,541,380 | 858,027,375 | 14,426,725 |

위는 원본 최종 `floor`가 적용된 실제 결과이며 독립된 연구 활성·레벨 주입 상태의 비교다. 연구 p4의 후속 보상 차이는 Fish 규모가 클수록 커지는 비선형 형태다. 예를 들어 1e50에서 2,719/746≈3.645배, 1e100에서 858,027,375/11,541,380≈74.344배다. 이는 **해당 주입 조건에서의 보상 비교**이며 플레이어가 p4를 정상적으로 획득하는 데 걸리는 시간이나 실제 최적 전략의 우월성을 의미하지 않는다.

| 누적 Prestige | Core 보상 |
|---:|---:|
| 1e449 | 0 |
| 1e450 | 1 |
| 1e451 | 1 |
| 1e455 | 1 |
| 1e459 | 1 |
| 1e460 | 2 |
| 1e470 | 2 |
| 1e500 | 6 |
| 1e550 | 10 |
| 1e650 | 21 |

Core는 누적 Prestige `1e450`에서 처음으로 1개 지급되는 기본 경계가 확인된다. 1e451~1e459에서는 1개에 머무르고 1e460에서 2개가 된다. Prestige와 Core 모두 현재 보유량이 아닌 누적 재화 기준의 리셋 요구 여부를 개별적으로 검증했다.


### 연구 p4 실제 선행 비용

원본 `RESEARCH.p4.require`는 **Prestige Shards 1e56개**를 요구한다([연구 원본](https://github.com/MrRedShark77/shark-incremental/blob/7c4003568bc62e070cb35e612674efce9ee2ef90/js/features/research.js)). 그러므로 p4 활성 상태에서 누적 Fish 1e36~1e50의 지급 예시는 **해금 완료 상태를 인위적으로 주입한 수학적 조건부 비교**이지, 그만큼의 누적 Fish만으로 p4를 실제로 획득할 수 있다는 뜻이 아니다. 장기 경제·해금 경로 시뮬레이션 없이 연구 p4를 추천하거나 보상 효율을 평가하면 안 된다.

## 검증 제한
- 각 관측점은 `getPlayerData()` 초기 상태에 재화·연구·레벨을 직접 주입하고 `updateTemp()` 후 `CURRENCIES.*.gain`을 계산했다.
- 정상 게임에서 높은 지수의 재화를 실제로 모았거나 연구·Shark Lv.20의 해금 비용을 계산한 것이 아니다.
- 전 구간의 프레스티지 효과, 조건별 하드캡, 누적 플레이 시간, 자동화 전략 및 리셋 후 행동을 전수 재현한 것이 아니다.
- 원본 레코드 2,551개·대표 공식 47개와 numeric_simulation_ready 플래그를 임의로 늘리지 않는다. 마이닝 표본 데이터로만 사용한다.
