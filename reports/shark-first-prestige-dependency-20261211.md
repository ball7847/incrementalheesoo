# Shark 최초 Prestige 앞 강화 해금·구매의 원본 경계 (2026-12-11)

## 출처 및 방법

공식 Shark Incremental 고정 소스: [commit 7c4003568bc62e070cb35e612674efce9ee2ef90](https://github.com/MrRedShark77/shark-incremental/tree/7c4003568bc62e070cb35e612674efce9ee2ef90).

[원본 VM 실험 코드](../games/shark/first-prestige-dependency-probe.cjs) · [22개 상태 고정 JSON](../games/shark/first-prestige-dependency-samples.json) · [이전 120초 성장 실험](shark-prestige-continuation-120s-20261211.md).

실행: `node games/shark/first-prestige-dependency-probe.cjs --check`

원본 SHA-256으로 검증한 Shark 스크립트를 로드해 강화 해금·가격·구매 및 누적 Fish 기반 Prestige 보상 함수를 직접 실행했다. **주입 상태 18개 구매 경계 + 4개 보상 경계**이며 성장 시간 및 정상 플레이 진행도는 측정하지 않았다. 근거는 원본 실행이나 성장 모델은 독립 의존성 실험 **M0**다.

## 강화 구매 경계

| 강화 | 해금 Shark 레벨 | 첫 Fish 비용 |
|---|---:|---:|
| s1 | Lv.3 | 100 |
| s2 | Lv.7 | 1,000,000 |
| s3 | Lv.15 | 1e21 |

각 강화에서 요구 레벨 바로 아래/정확히 요구 레벨(2종) × 첫 비용의 99%/100%/101%(3종), 총 **6개씩 18개** 조건을 테스트했다. 원본의 req·unl·cost·canAffordSharkUpgrade·buySharkUpgrade를 호출하고 구매 후 강화 레벨과 Fish 잔고를 확인했다. 요구 레벨에 못 미치면 Fish가 충분해도 구매되지 않았고, 레벨 조건을 만족해도 비용 미만의 Fish에서는 구매되지 않았다. 기타 연구·일괄 구매·후기 할인은 이번 범위 밖이다.

## 첫 Prestige 경계

원본의 Prestige 조건은 현재 Fish 보유량이 아닌 **누적 Fish 1e36 이상**이다.

| 누적 Fish를 주입한 상태 | 해금 | 초기 조건 원본 보상 |
|---|---|---:|
| 1e35 | 아니오 | 0 |
| 1e36 | 예 | 1 |
| 1e37 | 예 | 2 |
| 1e40 | 예 | 17 |

해당 원본 보상은 연구·다른 강화가 없는 초기 조건에서 측정했다. 주입 상태인 만큼 실제 플레이로 해당 재화를 모은 시간은 확인할 수 없다.

## 다음 원본 성장 경로에 적용

기존 120초 성장 구간에서 반복 s1 투자 정책은 Shark Lv.5, 누적 Fish 357,485.8, 초당 Fish 9,920에서 끝났다. 이번 원본 경계는 다음 핵심 의존성이 **Lv.7에서 s2 비용 1e6**, 이어서 **Lv.15에서 s3 비용 1e21**, 그리고 **Prestige 누적 Fish 1e36**임을 보여준다.

다음에는 Lv.7에 도달한 원본 상태에서 s2 구매를 실행해 효과 전후의 성장 시간을 먼저 검증하고, Lv.15 및 Prestige까지 확대하는 것이 타당하다. 그렇다고 모든 플레이 경로에서 s2/s3을 반드시 구매해야 한다고 단정할 수는 없다.

기존 13개 성장 구간·69개 정책 및 2,551개 정규화 레코드와 **중복 계상하지 않는다.** 신규 경계 22개는 성장 궤적이 아닌 원본 함수의 상태 주입 검증이다.
