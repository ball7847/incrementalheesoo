# Shark Incremental 첫 Prestige 이후 Shard 저축 7,200게임초 연장

[원본 Chromium 실험](../games/shark/second-prestige-7200s-browser.cjs) · [CI](../.github/workflows/shark-second-prestige-7200s.yml)

공식 Shark Incremental 원본 고정 SHA `7c4003568bc62e070cb35e612674efce9ee2ef90`의 56개 소스 파일 SHA-256을 재검증한다. 신선한 Fish1 원본에서 원본 30fps 경제 틱을 10Hz 가상 브라우저 입력으로 돌리고 실제 `shark-button`, 원본 `su-s1/s2/s3`, 원본 Prestige HTML `curr-top-0-btn`을 클릭한다. 첫 Prestige는 기존 동결 6,387.1게임초, 1 Shard 획득을 반드시 재현한다.

기존 [3,600초 후속 원본 실험](../games/shark/second-prestige-browser-summary.json)에서는 (1) 첫 Prestige 후 Shard1 유지 정책이 3,600초 내 두 번째 Prestige에 도달하지 못했으며, (2) Shard로 p1을 원본 DOM에서 구매한 정책은 **첫 Prestige 이후 2,105.7게임초**에 두 번째 Prestige 자격을 얻었다.

이를 비교해 이번에는 첫 Prestige 이후 최대 **7,200게임초**까지 같은 원본 구매 정책을 진행한다.

- `save-shard`: Shard1을 저축하고 s1/s2/s3 및 Shark 레벨만 구매해 7,200초 내 두 번째 Prestige 도달 여부를 원본 상태로 확인한다. 3,600초 스냅샷은 기존 원본 동결과 수치·레벨·누적 샤드가 같아야 한다.
- `buy-p1`: 첫 Prestige 직후 p1 1회 원본 구매. 기존 두 번째 Prestige 시각(2,105.7초 후 자격, 2,105.8초 후 실제 reset) 및 최종 원본 재화를 그대로 재현해야 한다. 일찍 두 번째 Prestige가 발생해 실험을 끝내므로 7,200초까지 방치했다고 주장하지 않는다.

각 실험은 새 게임에서 시작하며 상태·재화·시간 강제 획득, 빠른 캐시 상태 주입, 조작된 저장 파일을 사용하지 않는다. 원본 10Hz 가상 입력은 인간 플레이를 나타내지 않는다. Shard 저축 정책이 더 늦게라도 두 번째 Prestige에 도달하는지, 못 한다면 7,200초 시점의 Fish/Fish/s와 미도달 검열 시각을 분리해서 보고한다.

완료 전 신규 달성 시각은 미확정이다. M2 정책 범위 자료이며 전체 성장 곡선/일반 플레이·E4/M3 추가 인증·자동 밸런스 적격0에 영향을 주지 않는다.
