# DodecaDragons 0ed5454 자동 구매: 원본 소스 갱신·배포 충돌 경계

**근거 버전**: [DemoninCG/DodecaDragons `0ed545495bc779077a41832b24b164e6d85eeaa1`](https://github.com/DemoninCG/DodecaDragons/tree/0ed545495bc779077a41832b24b164e6d85eeaa1). 이 기록은 해당 *고정 저장소 커밋*을 조사한 것이며, 실제 운영 사이트 동등성을 보증하지 않는다.

## 자동화 호출 주기와 순서

| 소스 | 위치 | 고정 커밋에서 검토한 로직 |
|---|---|---|
| `scripts/script.js` | L2192–2196, L2358–2360 | `updateLarge()`의 시간 차이는 `Date.now()-timeSinceLastUpdate`로 구하고 callback은 `setInterval(updateLarge,500)`으로 등록. 'once per second' 주석과 달리 **명목 타이머 500ms**다. 실제 실행 간격/백그라운드 스로틀은 별도. |
| `scripts/script.js` | L2198–2203 | `goldPerSecond.div(timeDivider)` 생산 후 Fire auto bulk gate. |
| `scripts/script.js` | L2272–2275 | Uranium/Plutonium 수입 처리 후 `unlockedAchievements[0]>8 && minerAutoBuyMax`면 `buyMaxMiners()`을 호출. |
| `scripts/script.js` | L2306–2312, L2339–2341 | Blue Fire, Knowledge, Holy Fire, Plague, Planet 구매 자동 실행은 각 별도 게이트, `sigilResetterActive`는 후단에 처리. 자동화 하나로 병합할 수 없음. |
| `scripts/gold.js` | L16–29 | `buyMaxMiners`는 `Decimal.affordGeometricSeries`와 `Decimal.sumGeometricSeries`를 사용하며, Gold 비용은 `BMCost < e1e9`일 때 차감한다. 한 호출에 **최대 구매량**을 계산한다. |
| `scripts/gold.js` | L31–40 | `minerAutoBuyMax()`는 저장된 Boolean 토글을 전환한다. |
| `scripts/script.js` | L151 | 초기 게임 상태의 `minerAutoBuyMax: true`. 해금 자체와 활성 토글은 구분한다. |

**경고 — 운영 사이트 소스 충돌:** `sources/deployment-evidence.json`에서 `scripts/gold.js`는 `VERIFIED` (SHA256 `5ae7938e58a2b0732f449d702126facd335730c871caf2ae0c3fd9a7c1f243cc`), 그러나 `scripts/script.js`는 `CONFLICT` (운영 캡처 SHA256 `98e504f52209ab05ebf98949c277fc97798b665426ec19dc05a7897631aeebf0`, git blob expected `612a989b76c19c7ddb6a9db47513fe2b4181650e`, captured `7bcb78edcc75d29bd843cef51391b2559c17ffc2`). 따라서 본 일정은 저장소 고정 커밋의 설명이다. 운영 URL의 동일한 타이머/게이트가 확인되었다고 주장하지 않는다.

## 설계 도구 전환 지침

- 원본은 **callback당 1회 bulk dispatch**로 취급하고 '게임초마다 한 번' 또는 경과 초당 구매 횟수로 계산하지 않는다.
- 원본 Gold 생산의 wall delta 기반 수치와 구매 callback 횟수는 다른 단위다.
- 정적 함수의 정확한 문맥만 마이닝한 상태라 unlock 시각, 원본 게임 전체 효율, 백그라운드 실행/재접속 시 구매량, 오프라인 원본 구현은 별도 검증 대상.
- 합성 구조 엔진의 interval 주기와 DD callback scheduler는 명시적 패리티 테스트 없이 대응시키지 않는다.
