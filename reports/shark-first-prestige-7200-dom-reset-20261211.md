# Shark 첫 Prestige 실측 — 독립 원본 Chromium UI 전이

## 목표 및 원본 추적

공식 [Shark Incremental 원본 고정 커밋](https://github.com/MrRedShark77/shark-incremental/tree/7c4003568bc62e070cb35e612674efce9ee2ef90)의 56개 SHA-256을 검증했다. 새 플레이어/원본 HTML을 Chromium에서 초기화하고, 원본 `loop()` 및 실제 구매 버튼을 사용해 가상 게임 시간 0.1초마다 Shark 레벨·s1/s2/s3을 구매하는 정책을 실행했다. 플레이어 상태를 중간에 주입하지 않았다.

첫 Prestige 조건은 원본 `js/features/resets.js`에 정의된 `player.total_fish.gte(1e36)`이다. 이전 [3,600초 2정책 실험](./shark-first-prestige-browser-3600s-20261211.md)은 양쪽 모두 **미도달**, 이번 실험은 같은 지속재투자 정책을 최대 7,200초까지 연장했다.

[실제 브라우저 코드](../games/shark/first-prestige-7200-browser.cjs) · [고정 원본 관측](../games/shark/first-prestige-7200-dom-reset-summary.json) · [최초 GitHub CI](https://github.com/ball7847/incrementalheesoo/actions/runs/48798815938).

## 실제 관측 결과

| 지표 | 원본 Chromium 실행 |
|---|---:|
| 첫 s2 구매 | 501.4 게임초 |
| **첫 Prestige 가능 조건 충족** | **6,387.0 게임초** |
| **원본 UI Prestige 리셋 완료** | **6,387.1 게임초** |
| 리셋 직전 누적 Fish | 1.000407956019787e36 |
| 리셋 직전 보유 Fish | 2.1078399799244014e34 |
| 리셋 직전 Shark 레벨 | 19 |
| 리셋 직전 s1/s2/s3 | 797 / 15 / 4 |
| Prestige Shards | 0 → 1 |
| Prestige 총 누적 | 0 → 1 |
| Prestige 실행 횟수 | 0 → 1 |
| 해금 단계 feature | 0 → 1 |
| 보유 Fish·누적 Fish | 1 / 0으로 초기화 |
| Shark 레벨·s1/s2/s3 | 모두 0으로 초기화 |

**이벤트 시각**: 누적 Fish 조건을 만족한 원본 tick이 6,387.0초다. 실제 버튼은 그다음 원본 `loop()`가 UI를 갱신한 6,387.1초에 눌렀다. `curr-top-0-btn` 원본 버튼 클릭과 필요 시 원본 `popup-btn0` 확인 UI를 통해 리셋을 실행했다. 입력 상태를 임의로 수정하지 않고 실제 원본 `RESETS.prestige.reset(false)` 호출까지 도달했으며, 결과는 공식 소스의 초기화·Shards 지급·해금 상태와 일치했다.

**주의**: 리셋 직후 스냅샷의 `fishRate`는 리셋 이전 `tmp.currency_gain.fish` 캐시다. 아직 리셋 다음 `calc()` tick을 진행하지 않았으므로 이를 초기화 후 실제 Fish/s 값으로 해석하면 안 된다. 현재 보유 Fish와 누적 Fish, 구매 및 횟수 필드는 직접 원본 상태에서 확인한 값이다.

## 성장 설계 적용/한계

- 정상 초기 상태에서 원본 목표 수급→원본 버튼 구매→Prestige 보상 및 초기화까지 **연속한 하나의 구간**으로 확인됐다. 6,387.0초는 본 고정 구매 정책·가상 시간 스케줄러에 한정된다. 다른 강화 순서·조작 예산·실제 인간 플레이의 평균·최적 도달 시간은 확인할 수 없다.
- 기존 [첫 s2 E4/M3 구간](../growth-models/shark-first-s2-m3-evidence.json)과 달리 이번 표본은 첫 Prestige 리셋까지 포함한다. 별도 M3 인정은 56개 해시·원본 브라우저 경로·중간 체크포인트 교차대조·기준선·시간 단위 검증을 독립적으로 충족하는지 심사해야 한다.
- 리셋 순간에 Shards 1개를 받은 사실이 곧 이후 성장 회복 속도, 다음 Prestige까지 시간, 모든 리셋 효과의 최적성을 입증하지 않는다.
- 이번 결과 파일은 최초 [성공한 CI #48798815938](https://github.com/ball7847/incrementalheesoo/actions/runs/48798815938)에서 추출해 고정했다. 다음 실행부터는 기존 1e-8 상대오차, 실제 6,387.0/6,387.1초 및 보상/리셋 불변식에 따른 실패 게이트가 적용된다. 변경 임의 승격 금지.

**다음**: 리셋 다음 원본 tick에서 캐시가 업데이트된 Fish/s와 새로운 기본 수익, Prestige Shard 재투자 유무의 성장 회복 차이, 다음 Prestige 시점과 저장/오프라인 연속성을 별도 실험으로 검증한다. 자동 밸런싱 적격은 계속 false다.
