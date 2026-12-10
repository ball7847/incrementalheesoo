# DodecaDragons 배포 원본 150ms·500ms 생산 루프의 300초 상태 검증

출처: [공식 배포 script.js](https://demonin.com/games/dodecaDragons/scripts/script.js)와 [gold.js](https://demonin.com/games/dodecaDragons/scripts/gold.js), 저장소 `sources/deployment-evidence.json`의 파일별 SHA-256으로 고정했다. [신규 원본 실행 스크립트](../games/dd/large-tick-policy-probe.cjs) · [9정책 전체 스냅샷](../games/dd/large-tick-policy-samples.json) · [기존 500ms 모델](../reports/dd-native-time-policy-20261210.md).

## 코드에서 확인한 실제 스케줄

- `setInterval(updateSmall, 150)` : 약 150ms 간격으로 `game.goldPerSecond` 등을 갱신한다.
- `setInterval(updateLarge, 500)` : 약 500ms 간격으로 `timeDivider = max(1000 / elapsedMilliseconds, 0.0001)`를 산출하고 `game.gold += game.goldPerSecond/timeDivider` 형태로 생산량을 적립한다(분기 조건 충족 시).
- 초기 Fire=0 및 미해금 상태에서 `game.goldPerSecond = miners × (1+2 log10(1+Fire/10))`이며, 이 실험에서는 `miners`가 된다.
- 실제 브라우저의 두 타이머는 별도 큐에 의해 실행되므로 정확히 150/500ms로 재현될 수 있다는 보장은 없다. 이번 검증은 **명시적 정수 시계에서 스케줄한 반사실 모델**이다.

## 이번 실행 실험

초기 Gold 0/Miner 0, 클릭 1회/초, Platinum index3=0·1·2를 각각 주입한다. 50ms 공통 정수 시계에서 150ms마다 원본 초기 생산식, 500ms마다 원본 누적 Gold 적립식 (`timeDivider=2`), 1초마다 원본 `produceGold` 및 500ms 생산 적립 직후 `buyMiner` / `buyMaxMiners` (각 1회) / 무구매를 호출한다. 300초 경과, 10초 간격 30개 관측점 × 9정책이다.

| Platinum index3 | 정책 | 5 Miner | 10 Miner | 종료 Miner | 종료 Gold |
|---:|---|---:|---:|---:|---:|
| 0 | single | 51.5초 | 76초 | 36 | 343.5 |
| 0 | bulk | 52초 | 77초 | 36 | 293.9639 |
| 1 | single | 51초 | 74.5초 | 38 | 193.5 |
| 1 | bulk | 51.5초 | 76초 | 38 | 120.7068 |
| 2 | single | 50.5초 | 73.5초 | 40 | 131.5 |
| 2 | bulk | 51.5초 | 75초 | 40 | 55.3511 |
| 0·1·2 | none | 해당 없음 | 해당 없음 | 0 | 300 |

## 이전 모델과의 대조

**9개 정책 모두에서** 기존의 500ms마다 현재 Miner 값으로 즉시 생산을 계산한 모델과 이번 150ms 캐시 갱신 모델의 300초 종료 광부 수·Gold·최초/5번째/10번째 광부 도달시각, 10초 체크포인트가 일치했다. 원인은 이 실험에서 구매 명령이 항상 500ms 적립 직후에 발생하고, 그 뒤 다음 500ms 적립 전에 적어도 한 번 150ms 생산 캐시가 갱신되기 때문이다.

이 결과는 조건이 바뀌면 반드시 일치한다는 보장이 아니다. 타이머 지연, 생산 갱신 이전 UI 구매, 자동화, Fire/Dragon, 다른 강화, 저장/오프라인 정책, 브라우저 스케줄러를 구현하면 별도 검증이 필요하다. 특히 Platinum 조정은 실제 해금·구매 경로로 획득한 것이 아닌 테스트용 상태 주입이다.

이 실험은 **두 조건부 시간 모델의 대조**를 검증하며 게임 전체 엔진의 시간적 동치성을 주장하지 않는다. 콘텐츠 모집단·정규화 2,551개·대표 공식 47개·수치 시뮬레이션 준비 플래그는 변경하지 않았다.
