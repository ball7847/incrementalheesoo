# Shark s2 / p1 두 재화 구매 및 해금 조건 원본 대조

고정 원본 `SHARK_UPGRADES` 비용·구매 함수를 실행한 8개 상태 결과. 실행 원본 커밋 `7c4003568bc62e070cb35e612674efce9ee2ef90`.

| 업그레이드 | 초기 상태 | 비용 | 구매 가능 | 결과 |
|---|---|---:|---|---|
| s2 | Shark Lv.6, Fish 1e6 | Fish 1e6 | 아니오 | Lv.0 유지 |
| s2 | Shark Lv.7, Fish 999999 | Fish 1e6 | 아니오 | Lv.0 유지 |
| s2 | Shark Lv.7, Fish 1e6 | Fish 1e6 | 예 | Lv.1, Fish 0 |
| s2 | Shark Lv.7, Fish 1e7 | Fish 1e6 | 예 | Lv.1, Fish 9e6 |
| p1 | Prestige 수행 0회, Prestige 10 | Prestige 1 | 아니오 | Lv.0 유지 |
| p1 | Prestige 수행 1회, Prestige 0 | Prestige 1 | 아니오 | Lv.0 유지 |
| p1 | Prestige 수행 1회, Prestige 1 | Prestige 1 | 예 | Lv.1, Prestige 0 |
| p1 | Prestige 수행 1회, Prestige 100 | Prestige 1 | 예 | Lv.1, Prestige 99 |

`s2` 업그레이드는 Shark Lv.7 조건과 Fish를 소비하며, `p1`은 Prestige 횟수가 1회 이상인 조건과 Prestige Shards를 소비하는 경로를 이 초기 상태에서 검증했다. 원본에서 `p1`과 `s2`의 효과 적용 및 초기화 예외는 확인 대상에서 제외했다. 게임 전체의 해금 관계를 전수 확인한 것은 아니다.

- 원본 실행 및 회귀: `games/shark/purchase-s2-p1-probe.cjs --check`
- 고정 결과: `games/shark/purchase-s2-p1-cases.json`
- 정규화된 구매 상호작용: `games/shark/purchase-records.json`에 2개 추가 (총 4개).
- Shark 정규화 레코드 126 → 128, 6게임 합계 2,549 → **2,551**.

단순 비용 수열을 재현하는 것과 실물 재화 지불·선행 프레스티지의 해금 경로를 실행 검증하는 것은 별개다. 신규 게임 설계에서는 이 구분을 유지해야 한다.
