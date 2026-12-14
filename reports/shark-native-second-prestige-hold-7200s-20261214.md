# Shark Incremental 첫 Prestige 이후 Shard 저축 7,200게임초 연장

[원본 Chromium 실험](../games/shark/second-prestige-7200s-browser.cjs) · [CI](../.github/workflows/shark-second-prestige-7200s.yml)

공식 Shark Incremental 원본 고정 SHA `7c4003568bc62e070cb35e612674efce9ee2ef90`의 56개 소스 파일 SHA-256을 재검증한다. 신선한 Fish1 원본에서 원본 30fps 경제 틱을 10Hz 가상 브라우저 입력으로 돌리고 실제 `shark-button`, 원본 `su-s1/s2/s3`, 원본 Prestige HTML `curr-top-0-btn`을 클릭한다. 첫 Prestige는 기존 동결 6,387.1게임초, 1 Shard 획득을 반드시 재현한다.

기존 [3,600초 후속 원본 실험](../games/shark/second-prestige-browser-summary.json)에서는 (1) 첫 Prestige 후 Shard1 유지 정책이 3,600초 내 두 번째 Prestige에 도달하지 못했으며, (2) Shard로 p1을 원본 DOM에서 구매한 정책은 **첫 Prestige 이후 2,105.7게임초**에 두 번째 Prestige 자격을 얻었다.

이를 비교해 이번에는 첫 Prestige 이후 최대 **7,200게임초**까지 같은 원본 구매 정책을 진행한다.

- `save-shard`: Shard1을 저축하고 s1/s2/s3 및 Shark 레벨만 구매해 7,200초 내 두 번째 Prestige 도달 여부를 원본 상태로 확인한다. 3,600초 스냅샷은 기존 원본 동결과 수치·레벨·누적 샤드가 같아야 한다.
- `buy-p1`: 첫 Prestige 직후 p1 1회 원본 구매. 기존 두 번째 Prestige 시각(2,105.7초 후 자격, 2,105.8초 후 실제 reset) 및 최종 원본 재화를 그대로 재현해야 한다. 일찍 두 번째 Prestige가 발생해 실험을 끝내므로 7,200초까지 방치했다고 주장하지 않는다.

각 실험은 새 게임에서 시작하며 상태·재화·시간 강제 획득, 빠른 캐시 상태 주입, 조작된 저장 파일을 사용하지 않는다. 원본 10Hz 가상 입력은 인간 플레이를 나타내지 않는다. Shard 저축 정책이 더 늦게라도 두 번째 Prestige에 도달하는지, 못 한다면 7,200초 시점의 Fish/Fish/s와 미도달 검열 시각을 분리해서 보고한다.

완료 전 신규 달성 시각은 미확정이다. M2 정책 범위 자료이며 전체 성장 곡선/일반 플레이·E4/M3 추가 인증·자동 밸런스 적격0에 영향을 주지 않는다.

## 실제 원본 Chromium 실행으로 확정된 두 번째 Prestige

[전용 공식 원본 CI #49204443862](https://github.com/ball7847/incrementalheesoo/actions/runs/49204443862)가 source hash 56개와 첫 Prestige 및 +3600초 저장된 원본 경로를 재현했다. **Shard를 구매하지 않는 정책도 7200초 관측 안에서 둘째 Prestige에 도달했다.**

| 원본 정책 | 첫 Prestige | 첫 Prestige 이후 둘째 Prestige 자격 | 실제 둘째 Prestige 리셋 | 총 게임시각 |
|---|---:|---:|---:|---:|
| Shard1 저축(p1=0) | 6387.1초 | **6387.1초 후** | 6387.2초 후 | 12774.3초 |
| Shard1로 p1 즉시 구매 | 6387.1초 | **2105.7초 후** | 2105.8초 후 | 8492.9초 |

따라서 p1 즉시 구매 정책의 두 번째 Prestige 자격 도달 시간은 저축 대비 `6387.1 − 2105.7 = 4281.4`게임초 빠르고, 시간 비율 `6387.1 / 2105.7 ≈ 3.0332431`배다. 이 비율은 **같은 원본 초기 상태·동일 경제 tick/구매 규칙 두 정책의 관측값**이지 p1의 보편적 성장배율은 아니다.

둘째 Prestige 시 원본 UI는 첫 Shard 저축 정책에서 사용 가능 Shards2·p1레벨0·누적 Shards2, p1 구매 정책에서 사용 가능 Shards1·p1레벨1·누적 Shards2를 기록했다. 두 정책 모두 원본 Reset 버튼 및 확인 UI를 거쳐 둘째 Prestige times2가 됐다.

이전에 Shard 저축 정책의 첫 +3600초 이벤트가 `null`이던 이유는 **관측시간 부족**이다. 새 원본 +6387.1초 둘째 자격을 확인했으므로 과거의 "3600초 미도달"과 모순이 아니며 무한한 목표 시간으로 해석하면 안 된다.

[원본 동결 결과](../games/shark/second-prestige-7200s-summary.json) · [회귀 테스트](../tests/test_shark_second_prestige_7200s.py). CI는 10Hz 스크립트 클릭/원본 30fps 게임 콜백을 재생했으며 실제 인간 클릭 속도, 3번째 Prestige·상위 Core·오프라인·전역 최적 전략을 인증하지 않는다. E4/M3 인증 2구간/자동 밸런싱 적격0은 그대로다.
