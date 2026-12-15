# Shark 세 번째 Prestige: p1 구매 시점 3정책 실제 원본 비교

## 공식 SHA 고정 브라우저 관측

공식 Shark Incremental SHA `7c4003568bc62e070cb35e612674efce9ee2ef90`, 원본 소스 56개 SHA-256 검증, 원본 30fps 게임 루프와 10Hz 스크립트 UI 동작. 각 정책은 독립 **새 게임**에서 첫·둘째·셋째 실제 Prestige DOM UI 리셋까지 진행했다.

| 세 번째 Prestige까지 정책 | 첫째 환생 | 둘째 환생 | 셋째 환생 | 둘째→셋째 주기 | 셋째 환생 후 p1 / 사용 가능 Shard |
|---|---:|---:|---:|---:|---|
| **첫 Prestige 직후 p1 Lv.1 구매** | 6,387.1 | 8,492.9 | **10,598.7** | 2,105.8 | Lv.1 / 2 |
| **첫째 저축 후 둘째 Prestige 직후 p1 Lv.1 구매** | 6,387.1 | 12,774.3 | **14,880.1** | 2,105.8 | Lv.1 / 2 |
| **계속 Shard 저축** | 6,387.1 | 12,774.3 | **19,161.5** | 6,387.2 | Lv.0 / 3 |

<escape>각 시각 단위: 원본 루프를 스크립트로 진행한 가상 게임초. 실제 사람이 플레이한 시간은 아님.</escape>

기존 두 정책 공식 원본 실행: [Actions #49233745050](https://github.com/ball7847/incrementalheesoo/actions/runs/49233745050). 세 번째 지연구매 정책 원본 실행: [Actions #49425165677](https://github.com/ball7847/incrementalheesoo/actions/runs/49425165677). 소스 실측 개별 CSV/JSON이 아니라 실제 원본 Chromium JSON이며, [세 번째 정책 메타데이터 SHA](../growth-models/shark-delayed-p1-original-third-source-20261215.json) `fad60e0eb393edc2be4a3232802dd9298793c5c2bf6817d536ae439e9f743c7e`를 파일 바이트로 검증했다.

## 비교 계산

- **조기 구매 vs 둘째 환생 후 구매**: `14880.1 - 10598.7 = 4281.4`게임초 조기 구매가 빠르다. 세 번째 Prestige 직후 사용 가능한 Shard는 **둘 다 2개**다.
- **둘째 환생 후 구매 vs 끝까지 저축**: `19161.5 - 14880.1 = 4281.4`게임초 지연 구매가 빠르지만 사용 가능한 Shard는 2개와 3개로 다르다.
- **조기 구매 vs 끝까지 저축**: `19161.5 - 10598.7 = 8562.8`게임초 조기 구매가 빠르지만 Shard 1개 적다.
- 둘째→셋째 단일 사이클은 조기/지연 구매 두 경로 모두 `2105.8`게임초였다. 이는 **둘째 환생 이후 동일한 p1 Lv.1 효과·같은 일반 업그레이드 정책**에 해당하는 관측이다. 모든 저장·난이도·경제 주기에서 동일한 법칙임을 증명하지는 않는다.

## Pareto 판정

동일한 세 번째 Prestige UI 목표에서 **총 게임초 최소화**, **그때 사용 가능한 Shard 최대화**라는 두 목적만 사용한다.

- **조기 구매**는 지연 구매보다 시각이 빠르면서 Shard 수는 같으므로 **지연 구매 정책을 지배**한다.
- **계속 저축**은 Shard를 더 보유하지만 시간은 느리므로 조기 구매와는 서로 비지배다.
- 따라서 **이번 세 정책의 관측된 Pareto 정책은 `buy-p1`과 `save-shard` 두 개**다. 더 많은 정책을 탐색한 전역 최적해 목록은 아니다.

## 재현

```sh
python growth-models/shark_third_three_policy_frontier.py --check
```

[전용 GitHub Actions](../.github/workflows/shark-third-three-policy-frontier.yml)는 위의 공식 두 실행에서 **원본 JSON 3파일을 다시 다운로드**하고 SHA-256을 검증한 후 다음을 실행한다.

```sh
python growth-models/shark_third_three_policy_frontier.py \
 --buy-p1 shark-third-prestige-buy-p1-result.json \
 --save-shard shark-third-prestige-save-shard-result.json \
 --buy-after-second shark-delayed-p1-third-prestige-result.json \
 --check --output shark-third-three-policy-source-verified-frontier.json
```

해당 CI 통과를 확인하기 전에는 세 JSON의 자체 바이트 검사뿐 아니라 **3파일 통합 검증 성공**까지 완료했다고 주장하지 않는다. 수치 비교 자체는 원본 별도 CI 각각에서 확인된 실제 기록이다.

기존 E4/M3 범위 한정 인증 2구간, 6게임 전체 인증0, 엄격 자동 밸런싱 적격0은 변하지 않는다. 세 번째 환생 3정책 모두 M2 한정 원본 관측으로 유지한다.
