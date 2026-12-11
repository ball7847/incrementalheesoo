# Prestige Tree Rewritten: 최초 P→p11 구매→포인트 생산→두 번째 P 원본 연계 (2026-12-11)

## 목표 및 결론

이전 [11개 첫 Prestige 원본 보상 경계](tpt-first-prestige-native-boundaries-20261211.md)를 첫 연속 성장 구간으로 연장했다. **원본 mod.js의 초기값 10 Points**와 p11 구매·시간당 Point 발생 여부·두 번째 Prestige 진입을 원본 함수에서 직접 연결했다.

- 시작: `modInfo.initialStartPoints = Decimal(10)` (원본 선언), p 계층 `startData()`, 다른 계층 미해금.
- 원본 첫 P: `getResetGain('p')`→`canReset('p')`→`doReset('p')`→`rowReset(0,'p')`; P 보상1, 전역 Points0.
- 원본 p11 구매: `h.costMult11()`→`h.costExp11()`→`p.upgrades[11].cost()`→`canAffordUpgrade`→`buyUpg('p',11)`. 업그레이드 비용은 **P 1**이다(미해금 H 도전 조건). 구매 직후 P 잔액0.
- 원본 생산: `canGenPoints()`와 `getPointGen()`에서 p11 미구매 0 Points/s, 구매 후 기본 1 Point/s. 이후 `getResetGain/canReset/doReset` 원본 함수로 재차 Prestige.
- 시간 적립은 원본 함수값을 **실험적 고정 0.5초 틱에서 더하는 부분 스케줄러**이다. 브라우저의 실제 tick, UI, 레이어 효과 캐시 전체와 독립 대조하지 않았으므로 이 결과는 **M2**이다.

## 5개 정책·25초 관측

| 실험 정책 | 최초 P | p11 구매 | 두 번째 P | 25초 종료 Points |
|---|---:|---:|---:|---:|
| 최초 P 즉시, p11 즉시 | 0초 | 0초 | **10초** | 15 |
| 최초 P 즉시, p11 2초 지연 | 0초 | 2초 | **12초** | 13 |
| 최초 P 즉시, p11 5초 지연 | 0초 | 5초 | **15초** | 10 |
| 최초 P 즉시, p11 구매 안 함 | 0초 | 없음 | **미도달** | 0 |
| 최초 P 5초 지연, p11 즉시 | 5초 | 5초 | **15초** | 10 |

5개 정책에서 생산·구매 전이와 원본 리셋 진입을 확인했으며, `p11` 구매가 없는 상태에서는 **포인트 생산이 0이라 두 번째 P가 25초 내 발생하지 않았다**. 이는 해당 모델의 정책 결과이지 전체 원본 게임에서 25초가 지나도 진행할 수 없다는 증명은 아니다.

관측상 첫 p11을 5초 지연하면 둘째 P가 5초 늦춰진다. 이 초기 기본 경로에서는 최초 Prestige 10 Points와 p11 1P 구매가 강하게 연결돼 있으며, 초기 보상을 기다렸다 늘리는 정책은 최초 Point 생산 해금 시점을 함께 고려해야 한다.

## 재현 및 원본

- [원본 통합 실험 코드](../games/tpt/first-p11-two-prestige-probe.cjs)
- [5개 정책·상태 체크포인트 JSON](../games/tpt/first-p11-two-prestige-samples.json)
- 재현: `node --expose-internals games/tpt/first-p11-two-prestige-probe.cjs --check`.
- 고정 출처: [Prestige Tree Rewritten 배포 사이트](https://jacorb90.me/Prestige-Tree/). `source-audit.cjs`가 배포 원본 SHA-256을 확인하며 실행한다.

## 정확성 경계

원본 실행한 부분: 최초 Points 선언, p의 요구량·진입·보상·리셋, p11 구매와 비용, 미해금 H의 비용 배율, p11 전후 Point 생산 함수. 실제 숫자 연산은 원본 `break_eternity.js`다.

**대체/축소한 부분:** 업적·마일스톤·도전은 해당 조건이 없다고 주입했고 `hasUpgrade`는 구매 배열과 해금값으로 판정했다. `updateTemp/updateMilestones/updateAchievements/completeChallenge`의 내부 효과는 실행하지 않았다. 초기 다른 레이어의 복합 생산·업적은 제외했고 `side` 행은 비워뒀다. 시간 진행·구매 타이밍은 0.5초 고정과 인위적 0/2/5초 지연을 적용했으며 브라우저 공식 실행과의 시점 대조는 없다. 따라서 정상 사용자 행동의 평균·최적 경로가 아니며 M3/자동 밸런싱 준비를 선언하지 않는다.

## 다음 우선순위

원본 브라우저와 같은 `updateTemp`, 실제 point tick, `p11` UI 구매 가능 상태, 첫·둘째 P의 전후 체크포인트를 독립적으로 대조해야 M3 승격을 논의할 수 있다. 첫 P→p11→둘째 P 구간은 이후 리셋 간격/회복시간과 '초기 성장 잠금' 밸런싱을 설계할 때의 **검증 한계가 명시된 기초 증거**로만 사용한다.
