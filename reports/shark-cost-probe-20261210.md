# Shark Incremental 초기 업그레이드 비용 함수 69표본

## 방법

고정 배포의 브라우저 JavaScript를 SHA-256 확인 후 VM에서 로드하고 `getPlayerData()`, `reloadTemp()`, `updateTemp()` 4회를 실행했다. 이 **특정 초기 상태**에서 `SHARK_UPGRADES`에 등록된 비용 함수 23개를 찾고 각 함수에 `E(0)`, `E(1)`, `E(2)`를 전달했다. 반환된 원본 대형 수 엔진의 `.toString()`을 보존했다.

- 업그레이드 비용 함수 **23개**.
- 레벨 입력 **3종**.
- 총 실행 및 관측 **23 × 3 = 69개**, 오류 **0개**.
- 고정 기준 커밋 `7c4003568bc62e070cb35e612674efce9ee2ef90`.
- 원본: `js/features/shark.js`. 함수 실행 시점은 최초 초기화 이후이며 모든 업그레이드가 실제로 해금된 상태는 아니다.

## 대표 사례

| 업그레이드 | E(0) | E(1) | E(2) |
|---|---:|---:|---:|
| `s1` | 100 | 110.00000000000001 | 121.00000000000001 |
| `s2` | 1,000,000 | 10,000,000 | 약 239,008,986.34 |
| `s3` | 1e21 | 1e24 | 약 1.3653458984157978e28 |
| `p1` | 1 | 2 | 5 |

이 값은 *실제 구매 성공 여부*가 아니라 비용 함수가 해당 인자로 반환한 값이다. 코드 경로상 할인, 스케일링, 잠금 조건, 도전·자동화에 따른 보정은 별도로 검증해야 한다.

수치 일부에 소수 가수 표현이 포함되므로 단순 문자열 완전 일치가 아닌, **같은 지수 안에서 제한된 가수 오차만** 허용하는 회귀 검증을 적용한다. 지수·업그레이드 ID·출처가 바뀌면 실패한다. 특정 비용 함수를 3레벨에서 확인한 것은 전체 성장 공식의 전수 검증과 같지 않다.

## 결과 및 재현

- 원본 런타임 기록: `games/shark/upgrade-cost-samples.json`
- 통합 조회용 레코드: `games/shark/cost-records.json`
- 정규화 재생성: `games/shark/normalize_costs.py`
- 런타임 회귀 테스트: `games/shark/upgrade-cost-probe.cjs --check`
- 스키마·개수·ID 테스트: `tests/test_shark_cost_samples.py`

```sh
python tools/fetch_evidence.py shark --directory ../work
node games/shark/upgrade-cost-probe.cjs --check
python -m unittest discover -s tests -p test_shark_cost_samples.py -v
python database/query.py records --game shark --kind upgrade
```

**남은 작업:** 23개 비용 함수의 할인·해금·실제 구매 경로 검증, 다른 54개 업그레이드의 비용 함수, 23개 자동화 비용과 연구·리셋에 따른 코스트 변형, 고차 스케일링 및 후기 경로 대조. 해당 미검증 요소는 `numeric_simulation_ready: false`로 유지한다.
