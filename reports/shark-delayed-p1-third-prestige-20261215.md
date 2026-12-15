# Shark 원본: p1 투자 타이밍을 두 번째 Prestige 뒤로 미루는 정책

## 정책 및 원본 근거

Shark Incremental 공식 PIN `7c4003568bc62e070cb35e612674efce9ee2ef90`, `js/features/shark.js`의 `SHARK_UPGRADES.p1`은 `cost(l) = ceil(2^(l^1.1))`이고 Prestige Shard를 사용한다. 최초 Lv.0 구매 비용은 `ceil(2^0)=1 Shard`이다. 첫 두 Prestige를 저축하면 두 번째 원본 환생 직후 `shards=2, p1=0`이므로 p1 Lv.1 구매가 가능하다. (두 번째 이후 Lv.1→2 구매 비용은 2 Shard이나 **이 실험에선 시행하지 않는다**.)

- 기존 `save-shard` 원본 경로로 첫째/둘째 UI 환생을 완전히 다시 수행하고 각각 6387.1 / 12774.3게임초와 기존 120/3600초 체크포인트를 검증한다.
- 두 번째 실제 환생 직후 0.1게임초에 **원본 p1 구매 UI**를 한 번 클릭하며 `p1=1, shards=1`을 확인한다. 첫 Prestige 직후에는 구매하지 않는다.
- 세 번째 Prestige 자격 검사는 원본 30fps 게임 루프, 10Hz 정책 행동에 의해 계속 진행한다. 세 번째 리셋까지 또는 두 번째 리셋 이후 7200게임초까지 관측한다.
- 구매 이후 일반 Shark/s1/s2/s3 업그레이드 10Hz 원본 DOM 클릭은 기존 경로와 동일한 정책이다.
- 결과 JSON과 이전에 관측된 p1 **조기 구매**와 **계속 저축** 3주기를 비교하되, 확인된 원본 실행 결과가 나올 때까진 숫자를 기입하지 않는다.

[전용 GitHub Actions 원본 실행](../.github/workflows/shark-delayed-p1-third-prestige.yml), 결과 `shark-delayed-p1-third-prestige-result.json`.

이 자료는 **M2 한정 원본 관측**이며, 실제 사람 플레이 시간이 아니다. 그 외 강화·정책 최적성, 원본 전체 플레이 및 추가 E4/M3 인증은 주장하지 않는다.
