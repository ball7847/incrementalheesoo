# Prestige Tree Rewritten: 추가 10개 doReset 함수 630개 원본 호출

[기존 전체 28개 doReset AST 지도](tpt-all-reset-effect-map-20261211.md)에서 기존 5개 실행 검증 이외의 **10개 콜백**을 선정해 직접 실행했다. 원본 [layers.js](https://jacorb90.me/Prestige-Tree/js/layers.js)의 배포 SHA-256을 고정하고 AST에서 각 `doReset` 메서드를 추출했다.

[전체 630개 관측](../games/tpt/other-reset-callbacks-samples.json) · [회귀 스크립트](../games/tpt/other-reset-callbacks-probe.cjs). 실행 지침: `node --expose-internals games/tpt/other-reset-callbacks-probe.cjs --check`.

## 직접 실행 범위

`b,sb,sg,ss,hn,ma,mc,ne,id,c`의 **10개** 원본 `doReset` 메서드 × 상위/동일/하위 **9개 리셋 주체** × 조건 **7종** = **630회**.

`layerDataReset(layer,keep)`와 `addPoints(layer,amount)`는 부수효과 스파이로 대체했고, `hasMilestone`·`hasAchievement`·`hasUpgrade`는 명시한 조건 조합만 true를 반환한다.

| 대상 | 콜백 호출 | `layerDataReset` 호출 | 보존 목록 있는 호출 | `addPoints` 호출 |
|---|---:|---:|---:|---:|
| b | 63 | 49 | 14 | 0 |
| sb | 63 | 42 | 0 | 0 |
| sg | 63 | 42 | 0 | 0 |
| ss | 63 | 35 | 10 | 0 |
| hn | 63 | 21 | 6 | 0 |
| ma | 63 | 0 | 0 | 0 |
| mc | 63 | 0 | 0 | 0 |
| ne | 63 | 28 | 14 | 0 |
| id | 63 | 21 | 7 | 4 |
| c | 63 | 0 | 0 | 0 |
| **합계** | **630** | **238** | **51** | **4** |

`ma,mc,c`는 row6이므로 이번에 선택한 리셋 주체(최대 row6)가 이를 초과하지 않았고 `layerDataReset`이 호출되지 않았다. **항상 리셋되지 않는 계층**이라는 뜻이 아니라 *이 시험의 주체·행 범위에서* 그렇다는 뜻이다.

## 보존 및 보상 분기

- `ne`는 상위 리셋 주체가 `hn` 또는 `ma`인 경우 `thoughts`, `buyables`를 보존하고 마일스톤 ne1이면 `milestones`도 보존한다. 같은 row6 주체라도 `ai` 또는 `c`에서 리셋할 때는 이 목록을 보존하지 않는다.
- `id`는 `ma`가 리셋하면 `points`, `best`, `milestones` 목록을 반환하나, `ai`나 `c`의 리셋에서는 보존 목록이 비어 있다. 대신 `ai` 업그레이드22가 있으면 원본 코드가 `addPoints("id",4)`를 호출한다. 조건별 네 번의 스파이 호출이 발생했다. **실제 ID 포인트가 최종 저장에서 얼마가 되는지는 검증하지 않았다.**
- `b`는 t0·q0을 동시에 주입한 경우 `keep` 목록에 `milestones`가 **중복 두 번** 들어갈 수 있다. 실제 저장 함수에서 중복이 최종값을 바꾸는지 여부는 별도 테스트 대상이다.
- `ss`는 ba2 조건에서 `upgrades` 보존 호출을 보였다. `hn`은 ma1 조건에서 `milestones`, `upgrades` 보존 목록을 보였다.

## 본래 분석과의 구별

이전 [5개 계층 1,040회](tpt-reset-retention-matrix-20261210.md)와 이번 630회의 **합산 1,670개 격리 리셋 콜백 호출**에서 총 15개 계층의 일부 분기를 원본으로 검증한 셈이다. 나머지 **13개 doReset 메서드는 정적 지도에만 등록**했고 실행 검증 완료로 표시하지 않는다.

`player`의 실제 필드 변화, 전체 `rowReset` 전파, 저장 복구·호환성, 정상 게임 플레이의 마일스톤 획득 경로는 이번 10개 대상의 직접 실행 시험에 포함하지 않았다. 전체 6게임 정규화 2,551개·대표 수식 47개 및 자동 밸런싱 준비율은 변경하지 않았다.
