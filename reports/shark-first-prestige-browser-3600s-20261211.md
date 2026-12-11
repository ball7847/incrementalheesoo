# Shark 첫 Prestige: 원본 Chromium 3,600초 성장 구간 실측

## 원본 기준과 재현

공식 고정 [Shark Incremental](https://github.com/MrRedShark77/shark-incremental/tree/7c4003568bc62e070cb35e612674efce9ee2ef90)의 HTML/JS 원본 56개 SHA-256을 확인하고 Chromium에서 `loadGame()`으로 최초 상태를 생성했다. `loop()`를 가상 시계 10Hz로 매 틱 구동하고, 실제 게임 HTML 버튼을 클릭해 Shark 레벨/강화 구매를 실행했다. 직접 Player·재화·레벨 값을 주입하지 않았다.

원본 `js/features/resets.js`의 `RESETS.prestige.require` 판정은 `player.total_fish.gte(1e36)`이다. Prestige **가능 상태**와 실제 Prestige **리셋 실행**은 구분했다. 이번 실험은 가능 상태를 처음 관측하거나 최대 3,600 게임초에 종료하며 실제 리셋 버튼을 누르지 않는다.

[원본 브라우저 실행기](../games/shark/first-prestige-browser.cjs) · [동결 관측 요약](../games/shark/first-prestige-browser-3600s-summary.json) · [GitHub CI 최초 실험](https://github.com/ball7847/incrementalheesoo/actions/runs/48796928463).

## 3,600초 관측

| 정책 | 첫 s2 | 첫 Prestige 가능 | 3,600초 Shark Lv | s1/s2/s3 구매 | 누적 Fish | Fish/s |
|---|---:|---|---:|---|---:|---:|
| s1 120초 이후 중단·s2 1회 | 188.2초 | **미관측(null)** | 11 | 61 / 1 / 0 | 374294984137.50305 | 120814254.00000171 |
| s1/s2/s3 계속 재투자 | 501.4초 | **미관측(null)** | 18 | 714 / 14 / 3 | 3.815311172757596e32 | 1.1619763729412715e30 |

- 같은 3,600초 시점 두 정책 모두 `totalFish<1e36`이고 `prestigeReady=false`였다. **첫 Prestige까지 걸리는 시간은 아직 확인할 수 없다.** 3,600초 이후에는 도달할 수 있어도 이 데이터만으로 그 시각을 특정하지 않는다.
- 두 정책 모두 소스 내부 `player.prestige.times===0`, 원본 단계 feature0, 오프라인 비활성 상태를 유지했다.
- `s1 120초 중단` 정책은 목적이 첫 s2까지 성장하는 기존 짧은 경로의 재사용이며, 무조건 첫 Prestige에서 우수한 정책이 아니다. 지속 재투자는 후반 산출량이 더 높아진 반면 첫 s2는 훨씬 늦다.
- 모든 정책이 0.1초마다 최대 1회 Shark 레벨 구매 및 강화별 DOM 버튼 클릭 기회를 가진다. 이는 사람 평균 클릭 빈도/체류 시간을 대표하지 않는다.

## 성장 모델에 반영할 지표

1. 첫 Prestige 요구량 `1e36`은 원본 고정 문턱이다. 원본 누적 Fish와 현재 보유 Fish가 같은 통화라도 **Prestige 문턱은 누적 Fish**를 본다.
2. 시뮬레이션을 조기에 종료했으면 정확한 이벤트 시간 대신 `firstPrestigeReady=null`, `censor_horizon=3600`을 반드시 보존한다.
3. 첫 s2 최단 도달(기존 정책 188.2초)과 장기 생산 성장(재투자 정책 3,600초 더 높은 생산률)은 서로 다른 목표함수다. 한쪽 정책이 모든 시점 최적이라는 해석을 금지한다.
4. [별도 E4/M3 인증 후보](../growth-models/shark-first-s2-m3-evidence.json)는 **처음→첫 s2** 구간 한정이고, 이번 첫 Prestige 미달성 실험에 M3를 자동 적용하지 않는다.

**다음 실험**: 첫 Prestige 문턱을 달성할 때까지 지속 재투자 정책의 가상 시간을 늘려 실제 정상 원본 경로의 유효 이벤트 시간을 관측하고, 당시 `RESETS.prestige.reset()` 호출의 보상·초기화·이후 효과를 점검한다. 이번 PR의 3,600초 고정 기준선을 보존하며 기존 데이터를 덮어쓰지 않는다.
