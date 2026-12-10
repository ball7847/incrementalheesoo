# Prestige Tree Rewritten: 다섯 계층의 보존·초기화 1,040개 원본 함수 실행

고정 원본: [공식 layers.js](https://jacorb90.me/Prestige-Tree/js/layers.js) · SHA-256 `4dcf86048b79881113ff3ccef01d14c2a34876d10a19eb57a669b5ebd8445f04`.

- 조사 대상은 `p` Prestige, `t` Time Capsules, `e` Enhance, `s` Space Energy, `m` Magic 계층의 `doReset(resettingLayer)` **원본 함수 5개**.
- 리셋 주체 **13개 계층**과 마일스톤·업적 조합 **16개**를 교차. `5 × 13 × 16 = 1,040`개 함수 직접 호출.
- [원본 실행 기록](../games/tpt/five-layer-reset-samples.json) · [회귀 검증](../games/tpt/five-layer-reset-probe.cjs) (`--check`). 원본 AST 메서드를 VM에서 실행하고 `layerDataReset(layer, keep)` 호출 여부와 `keep` 목록을 스파이로 캡처했다. `hasMilestone`, `hasAchievement` 결과는 주입 조건으로 제공한다.

## 계층별 검증 범위

| 계층 | 직접 호출 | `layerDataReset` 실행 | 보존 항목 1개 이상 지정 |
|---|---:|---:|---:|
| p | 208 | 192 | 41 |
| t | 208 | 112 | 49 |
| e | 208 | 112 | 42 |
| s | 208 | 112 | 49 |
| m | 208 | 32 | 6 |
| **합계** | **1,040** | **560** | **187** |

`layerDataReset` 호출 여부의 주요 조건은 `layers[resettingLayer].row > this.row`다. 같은 행이나 낮은 행은 이 호출을 발생시키지 않는다. 보존 조건은 호출 전 `keep` 배열을 결정한다.

## 확인한 보존 조건

| 대상 계층 | 활성 조건 | 보존 목록(해당 원본 콜백) |
|---|---|---|
| p | b 마일스톤0으로 b 리셋 | upgrades |
| p | g 마일스톤0으로 g 리셋 | upgrades |
| p | e 마일스톤1으로 e 리셋 | upgrades |
| p | t 마일스톤1으로 t 리셋 | upgrades |
| p | s 마일스톤1으로 s 리셋 | upgrades |
| p | 업적 a41 | upgrades (상위 행 리셋 시) |
| t | q 마일스톤0 | milestones |
| t | q 마일스톤2 또는 업적 a64 | upgrades |
| e | q 마일스톤2 또는 업적 a64 | upgrades |
| s | q 마일스톤0 | milestones |
| s | q 마일스톤2 또는 업적 a64 | upgrades |
| s | q 마일스톤2 + 리셋 주체 q 또는 h | 추가로 buyables, spent |
| m | hn 마일스톤0 | milestones |

특히 Space Energy `s`의 q2 보존 목록은 상위 리셋 주체가 q 또는 h일 때 `['upgrades','buyables','spent']`이며, 다른 상위 계층으로 리셋하면 `['upgrades']`다. 마일스톤 q0도 있으면 선행 `milestones`가 추가된다. 따라서 단순히 **마일스톤 소유 여부만으로 보존 목록을 판정할 수 없다. 리셋 주체 ID도 입력이어야 한다.**

## 제한

이 실험은 원본 `doReset` 콜백 내부의 `keep` 결정 및 `layerDataReset` 호출을 검증한다. 실제 `layerDataReset` 함수의 필드별 변경·저장 파일 마이그레이션·모든 계층의 전체 연쇄 리셋과 같은 종단 검증은 아니다. `p,t,e,s,m` 외의 `doReset` 콜백을 실행한 것으로 표시하지 않는다. 진척과 재화 상태는 적법한 정상 플레이 경로를 거치지 않은 주입 상태다.

기존 2,551개 정규화 레코드, 47개 대표 수식, 게임 전수 완료율 미확정 상태를 유지한다.
