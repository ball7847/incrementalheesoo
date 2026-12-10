# Prestige Tree Rewritten Space 계층의 실제 저장 필드 리셋 통합 검사

고정 배포 원본: [layers.js](https://jacorb90.me/Prestige-Tree/js/layers.js) · [game.js](https://jacorb90.me/Prestige-Tree/js/game.js) · [utils.js](https://jacorb90.me/Prestige-Tree/js/utils.js), 각 파일별 SHA-256은 [전체 결과](../games/tpt/space-real-reset-samples.json)에 기록.

이번 단계에서는 기존의 [1,040개 keep 배열 실행 실험](tpt-reset-retention-matrix-20261210.md)과 달리, **원본 `layers.s.doReset()` / `layerDataReset()` / `resetBuyables()` / `layOver()` 네 함수를 함께 실행**했다. `getStartBuyables` 및 `getStartChallenges` 반환값과 `alwaysKeepTheseVariables=[]`만 실험 입력으로 대체했다.

## 주입한 초기 Space 상태

`unlocked=true`, `first=123`, `points=99`, `best=199`, `spent=15`, `buyables[11]=3`, `upgrades=[11,12]`, `milestones=[0,1]`, `spentOnBuyables=8`, `auto=true`, `autoBld=true`, `pseudoUpgs=[77]`. 각 시나리오는 이 상태를 새로 만들고 리셋 주체와 마일스톤·업적만 바꾼다. 원본 Decimal 수치 엔진으로 실행했다.

## 리셋 직후의 실제 최종 필드

| 상황 | points | spent | buyables[11] | upgrades | milestones | spentOnBuyables |
|---|---:|---:|---:|---|---|---:|
| 아무 조건 없이 q 리셋 | 0 | 0 | 0 | [] | [] | 0 |
| q2 보유, q 리셋 | 0 | 15 | 3 | [11,12] | [] | 0 |
| q2 보유, h 리셋 | 0 | 15 | 3 | [11,12] | [] | 0 |
| q2 보유, ma 리셋 | 0 | 0 | 0 | [11,12] | [] | 0 |
| q0+q2 보유, q 리셋 | 0 | 15 | 3 | [11,12] | [0,1] | 0 |
| 업적 a64 보유, q 리셋 | 0 | 0 | 0 | [11,12] | [] | 0 |
| q0 보유, q 리셋 | 0 | 0 | 0 | [] | [0,1] | 0 |
| q2 보유, **s 같은 행** 리셋 | 99 | 15 | 3 | [11,12] | [0,1] | 8 |

모든 시나리오에서 실제 `mod.js`의 항상 보존할 필드 목록에 포함되는 `auto=true`, `autoBld=true`, `pseudoUpgs=[77]`이 유지됐다. 모든 상위 계층 리셋에서는 `best=0`이 되고, `unlocked=true`, `first=123`은 기본으로 유지됐다. 마지막 같은 행 리셋에서는 `layerDataReset`이 호출되지 않아 `best=199`도 유지됐다.

## 새로 확인한 보존 정책

**`spent`와 `spentOnBuyables`는 별도의 필드다.** 원본 Space `doReset`의 `keep.push("spent")`는 Space 사용량 `player.s.spent`를 보존하는 것이며, `resetBuyables()`가 리셋하는 `player.s.spentOnBuyables`까지 보존하지 않는다. q2가 있어 `buyables[11]=3`을 유지한 상황에서도 후자는 0으로 리셋된다.

즉 단순히 `buyables`을 보존했다고 해서 구매에 소모된 관련 누적 지출 기록까지 전부 보존한다고 해석할 수 없다. 실제 밸런싱에서는 `spent`와 `spentOnBuyables`를 서로 다른 상태 변수로 추적해야 한다.

## 검증 범위

이 결과는 **원본 함수·원본 항상 보존 목록·원본 초기화 함수를 결합 실행**한 결과다. 다만 테스트 레이어 레지스트리의 구매 항목은 index 11만 설정한 축소 상태이며, 초기 저장의 구매·업그레이드 값은 직접 주입했다. 실제 게임의 모든 업그레이드/챌린지 목록, 전체 `doReset`/rowReset 루프, 저장 마이그레이션 및 정상 플레이의 획득 경로는 미검증이다. 다른 계층 전체에 같은 결과를 일반화하지 않는다.

[실험 소스](../games/tpt/space-real-reset-probe.cjs) · [8개 실제 실행 결과](../games/tpt/space-real-reset-samples.json). 전체 정규화 2,551개, 대표 수식 47개 유지.
