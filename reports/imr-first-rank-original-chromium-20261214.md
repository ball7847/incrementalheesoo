# Incremental Mass Rewritten — 원본 20Hz Chromium 첫 Rank 타이밍 검증

## 원본 실행과 비교 정책

[공식 IMR 고정 커밋](https://github.com/MrRedShark77/incremental-mass-rewritten/tree/be018c7d0864c3a9710724ee287075b9a479a822)의 배포 파일 **46개 SHA-256 전부 일치**를 확인하고 실제 원본 HTML/JS를 Chromium에서 로드했다. `loadGame()`이 설정하는 `loop()` 간격 `1000/FPS=50ms`를 포착해 가상 게임초 90초까지 전체 `updateTemp→updateHTML→calc`를 구동했다. 원본 초기화 Mass0·Rank0·Muscler0에서 시작하며, 기존 부분 VM처럼 `player.quotes`에 상태를 주입하지 않았다.

- **방치 정책**: Rank 사용 없이 90초까지 진행.
- **첫 Rank 정책**: 원본 `tmp.ranks.rank.can`이 처음 참이 되는 시점에 공식 `RANKS.reset('rank')` 호출. 이는 **원본 함수를 직접 호출한 정책으로 UI 버튼 클릭은 아니다**.
- 동일 20Hz 초 단위 90개 체크포인트를 각각 실측하여 기존 제한적 원본 함수 VM [90초 5정책](../games/imr/rank-muscler-investment-90s-samples.json)과 비교했다.

[실행 코드](../games/imr/first-rank-browser.cjs) · [동결 결과](../games/imr/first-rank-browser-90s-summary.json) · [최초 성공한 원본 CI](https://github.com/ball7847/incrementalheesoo/actions/runs/49185017189).

## 실제 발견

| 지표 | 원본 전체 Chromium | 기존 부분 VM |
|---|---:|---:|
| 첫 Rank 구매 가능 판정 | **5.10 게임초** | **5.05 게임초** |
| 첫 Rank 실제 원본 reset 호출 | **5.10 게임초** | **5.05 게임초** |
| 90초 방치 Mass | 179.99999999999406 | 전체 체크포인트 일치 |
| 90초 방치 생산률 | 2 Mass/s | 동일 |
| 90초 첫 Rank 정책 Mass | 84.89999999999732 | 비교 참조와 최대 상대오차 5% |
| 90초 첫 Rank 정책 생산률 | 1 Mass/s | 동일 |
| 90초 후 Rank/Muscler | Rank1 / Muscler0 | 매 초 체크포인트 Rank 일치 |

- 최초 Rank 가능 시각은 **50ms=원본 게임 1틱** 차이다. 단순 이벤트 시각을 5.05초로 복제한 기존 VM은 `loop()` 내부의 원본 임시값·표시·생산 갱신 타이밍을 완전히 모사하지 못한다. 정확한 차이를 단순 소수 정밀도 문제로 단정하지 않는다.
- 체크포인트별 방치 Mass 및 생산률은 기존 원본 함수 VM과 일치했다. Rank 구매 정책은 가장 큰 상대 Mass 오차가 5%였으며 Rank/생산률의 초단위 상태는 같았다. 이것은 단일 이벤트의 50ms 차이가 구매·환생 이후의 잔액 궤적에 영향을 준다는 구체적인 교차검증 사례다.
- **비교 등급**: 신선한 원본 Chromium 전체 루프 및 원본 Rank 함수 실행의 독립 경로를 확보했다. 하지만 Rank 버튼의 실제 DOM 클릭, 이후 Muscler 구매/자동화·저장·오프라인·정확한 원인 하위 함수 분리는 미검증이므로 **M2 독립 원본 비교**로 유지한다.

## 재현 및 사용 제한

`node games/imr/first-rank-browser.cjs SOURCE_DIR http://127.0.0.1:8767/`는 원본 소스 복제 및 Playwright Chromium을 요구한다. 전용 CI에서 46개 파일 해시와 180개 1초 체크포인트를 다시 계산하고, 고정 사건 시각/최종 상태/부분 VM 최대 오차를 검증한다.

시간은 **가상 게임초**, 사람 평균 플레이 시간이 아니다. 무조건 최적 Rank 정책이나 User 게임의 초기 Rank 요구량을 제안하는 근거로 사용해서는 안 된다. 자동 밸런싱 적격 false이며 기존 6게임·14 레거시 구간 및 E4/M3 2구간에 중복 산입하지 않는다.
