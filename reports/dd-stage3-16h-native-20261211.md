# DodecaDragons Stage2 이후 16시간 고정 원본 함수 투자 정책 (2026-12-11)

## 목표와 원본 검증 범위

기존 [성체 Dragon 이후 Fire 투자 4시간](dd-post-adult-fire-investment-14400s-20261211.md) 실험을 **성체 Dragon 해금 이후 16시간**으로 연장하여 Stage3 요구 Gold 1e12 도달 여부를 확인했다. 고정 배포 2026-12-10 `web-1.0.0`, 6개 JavaScript SHA-256은 [원본 관측 JSON](../games/dd/stage3-long-horizon-samples.json)의 `source_sha256`에 기록했다.

[재현 코드](../games/dd/stage3-long-horizon-probe.cjs)는 초기 4시간 동안 얻은 **부분 모델의 성체 Dragon 해금 이후 상태를 주입**한다. 원본 Gold/Fire 생산식 블록 및 `buyFireUpgrade`, `produceGold`, 조건부 `upgradeDragon(2)`를 호출하되 전체 `updateSmall/updateLarge`, Alchemy/Platinum, 원본 브라우저 타이머, 저장은 재현하지 않는다. **정상 UI 도달 시간, 인간 플레이 시간, M3 인증이 아니다.**

4개 정책은 Fire1 보유(false/true) × Fire2/4 또는 Fire2/4/5 구매의 직교 조합이다. 50ms 루프, 150ms 생산량 캐시 갱신, 500ms 재화 적립, 1초마다 Gold 생산 클릭, 500ms마다 우선순위 Fire 업그레이드 1회 구매를 시도한다. 30분마다 상태를 기록한다.

기존 4시간 실험의 겹치는 30분 체크포인트 **8개 × 4정책 = 32개**와 기존 구매 이벤트를 원본 Decimal 문자열까지 완전 동일성으로 대조하였다. 이전 원본 14정책 전체를 새 실험으로 중복 집계하지 않는다.

## Stage2 이후 16시간 실제 결과

| Fire1 시작 상태 | 강화 정책 | 16시간 Gold | 16시간 Gold/s | Stage3 |
|---|---|---:|---:|---|
| 없음 | Fire2+4 | 18,251,454,729.51 | 435,067.79 | 미도달 |
| 없음 | Fire2+4+5 | 79,227,719,668.78 | 1,810,833.56 | 미도달 |
| 보유 | Fire2+4 | 91,490,608,799.82 | 2,158,178.09 | 미도달 |
| 보유 | Fire2+4+5 | **383,372,589,250.63** | **9,163,437.12** | 미도달 |

모든 정책의 `first.dragonStage3`는 `null`, 종료 `dragonStage=2`였으며 가장 빠른 정책도 요구 Gold 1조의 약 **38.34%**에 해당한다. 나머지 61.66%의 필요 재화가 같은 생산률로 쌓인다고 가정하면 다른 결과가 나오지만 실제 Gold/s가 Fire 및 강화에 따라 변하므로 **도달 시각의 단순 외삽은 금지**한다.

기존 4시간 자료에서 Fire1 보유+2/4/5는 Gold 1e9에 717.5초 만에 도달했고, 16시간에는 누적 Gold 3833.7억까지 축적했다. Fire5 투자 효과와 Fire1 초기 상태는 서로 독립적인 조작 조건이 아니다. Fire1 시작 상태 자체가 이전 실험의 축소 경로에서 유래하므로 두 시작 상태를 동일 초기 플레이의 무작위 전략으로 비교해서는 안 된다.

## 추가할 실험과 구체적 재현

```sh
python tools/fetch_evidence.py dd --directory ../work
node --expose-internals games/dd/post-adult-fire-investment-probe.cjs --check
node --expose-internals games/dd/stage3-long-horizon-probe.cjs --check
```

우선 Fire1 보유+Fire2/4/5 정책을 **Stage2 이후 16시간을 넘어서** 계속 실행해 첫 Gold1e12 도달/원본 `upgradeDragon(2)`가 성공하는 시점과 리셋·생산 영향까지 확인한다. 이 연장은 축소된 초기 상태를 바꾸지 않아야 하고, 16시간까지의 신규 관측 전체를 재현해야 한다. 정책이 Stage3에 도달하지 못하면 시간 상한 및 `null`을 유지한다.

증분형 경제 설계에 대한 제한적 결과: 목표 Gold 2천만/10억의 최초 도달 시간과 Stage3 목표 Gold 1조의 장기 도달 능력은 별개의 검증 목표다. 두 목표 사이의 자본 투자·수익 규모를 하나의 소프트캡이나 명시된 성장 구간으로 단정할 수 없다. 원본 16시간 구간으로 확인되지 않은 목표 시간 또는 정책 최적성은 주장하지 않는다.
