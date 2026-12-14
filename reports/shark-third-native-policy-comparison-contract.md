# Shark 원본 세 번째 Prestige 정책 비교 분석 계약

## 실제 원본 관측 결과 확인 — 2026-12-14

공식 고정 Shark 56파일 SHA를 검증한 [원본 Chromium CI #49233745050](https://github.com/ball7847/incrementalheesoo/actions/runs/49233745050)의 **정책별 별도 fresh 페이지**에서 실제 세 번째 Prestige UI 리셋과 3회 Prestige 누적 기록을 확인했다. 원본 JSON 파일과 SHA-256 및 수치 요약은 [증거 동결](../growth-models/shark-third-native-two-policy-results-20261214.json)에 있다.

| 실제 원본 지표 | p1 즉시 투자 | Shard 계속 저축 |
|---|---:|---:|
| 첫 Prestige UI 누적시각 | 6387.1초 | 6387.1초 |
| 두 번째 Prestige UI 누적시각 | 8492.9초 | 12774.3초 |
| 세 번째 Prestige 가능 — 둘째부터 | 2105.7초 | 6387.1초 |
| **세 번째 실제 UI 누적시각** | **10598.7초** | **19161.5초** |
| **둘째→셋째 UI 환생 간격** | **2105.8초** | **6387.2초** |
| 세 번째 환생 후 p1 레벨 | 1 | 0 |
| 세 번째 환생 후 소지 Shard | 2 | 3 |
| 세 번째 환생 후 누적 획득 Shard | 3 | 3 |
| 세 번째 환생 후 생산율 Fish/s | 6.924892499732278×10^33 | 2.3082974999103807×10^33 |

- **둘째→셋째 주기 단축량**: `6387.2 − 2105.8 = 4281.4`게임초.
- **저축 정책 대비 주기 단축률**: `4281.4 ÷ 6387.2 × 100 = 67.03093687374749...%`.
- 게임 시작부터 세 번째 환생까지 누적시간 차이는 `19161.5 − 10598.7 = 8562.8`게임초다. 이 값과 **한 번의 환생 주기 단축량 4281.4초는 다른 지표**다.
- 두 정책 모두 세 번째 실제 UI 리셋 및 Shard 지급을 확인했다. p1 즉시 구매 정책은 이후 얻은 Shard를 추가로 투자하지 않은 **Lv.1 유지** 경로다.

원본 실행 아티팩트와 파일 SHA-256:

- [p1 즉시 투자 원본 JSON 아티팩트 #16726556635](https://github.com/ball7847/incrementalheesoo/actions/runs/49233745050/artifacts/16726556635), SHA-256 `c44c6e4f6b93b410b1c73b99d8c1a60d0418103edd3cb31fb84aa52f88badb1f`.
- [Shard 저축 원본 JSON 아티팩트 #16727420944](https://github.com/ball7847/incrementalheesoo/actions/runs/49233745050/artifacts/16727420944), SHA-256 `235115b54def79a67df22a5986da895d160ac1ca06cc413f87d1be062d4cee65`.

**출처 단계:** 공식 원본 Chromium에서 실제 UI 환생을 확인한 M2 범위 제한 실험. 기존 첫 s2·TPT 첫 두 P의 E4/M3 인증 2구간은 그대로다. 자동 밸런싱 가능 판정/전 정책 최적성/사람 플레이 시간은 여전히 확인되지 않았다.


두 정책의 새 원본 Chromium 실행으로 생성된 `shark-third-prestige-buy-p1-result.json` 및 `shark-third-prestige-save-shard-result.json`을 비교하는 **파생 분석**이다. 원본 공식 소스 PIN `7c4003568bc62e070cb35e612674efce9ee2ef90`, 56개 SHA-256, 각 독립 새 시작, 10Hz 스크립트 입력·원본 30fps 경제 루프를 전제로 한다.

```sh
python growth-models/shark_third_native_policy_analysis.py \
  --buy-p1 shark-third-prestige-buy-p1-result.json \
  --save-shard shark-third-prestige-save-shard-result.json \
  --output shark-third-native-policy-comparison.json --check
```

각 정책에서 첫·둘째 UI Prestige 시간이 기존 [동결 원본](../games/shark/second-prestige-7200s-summary.json)과 동일한지 검증한다. 이후 세 번째 Prestige는 **가능 시각과 실제 리셋 버튼 클릭 시각을 구분**하고, 출처에서 검증한 0.1게임초 입력 틱 차이를 보존한다. 셋째 환생에서 Shard 보상 지급, Prestige 횟수 3, 원본 상태 초기화가 확인된 경우에만 실제 소요 시간을 기록한다.

세 번째 환생이 7,200게임초 내 발생하지 않으면 `right_censored=true`·소요 시간 `null`이다. 하나라도 미관측이면 투자 정책 간 소요 시간 절감량/절감률은 **계산 불가(null)**다.

둘 다 관측된 경우에만 다음 수식을 사용한다.

```text
각 3회차 환생 간격 = 세 번째 실제 UI Prestige 시각 - 두 번째 실제 UI Prestige 시각
p1 투자 단축(게임초) = Shard 저축 간격 - 첫 p1 투자 간격
p1 투자 단축(%) = 단축(게임초) / Shard 저축 간격 × 100
```

첫 Shard 투자 정책은 첫 Prestige 직후 p1을 산 뒤 **두 번째 환생에서 새로 얻은 Shard는 저축**한다. 첫 Shard 저축 정책은 첫 번째와 두 번째 모두 저축한다. 이 차이를 임의로 동일 정책이라 표기하거나 다른 강화 구매 최적성으로 일반화하면 안 된다.

기존 제한된 E4/M3 2개 인증은 변동 없고, 이번 3회차 원본 실험은 M2 경로 관측이며 전체 게임/실제 사람 플레이/자동 밸런싱을 검증하지 않는다.

**실제 세 번째 Prestige 데이터 확보와 엄격 CI 완료 후에만 숫자·결론을 보고서에 추가한다.** 이 문서와 합성 회귀 테스트 자체는 세 번째 환생 발생을 입증하지 않는다.
