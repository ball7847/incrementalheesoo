# Prestige Tree Rewritten: 초반 15개 계층 layerShown 원본 실행

원본: [공식 배포 layers.js](https://jacorb90.me/Prestige-Tree/js/layers.js), SHA-256 고정. 기존 [2,116개 콜백 AST 지도](tpt-callback-dependency-audit-20261210.md)에서 표시 조건인 `layerShown()`의 실행 검증을 시작했다. [105개 조건 결과 JSON](../games/tpt/layer-shown-runtime-samples.json) · [재현 스크립트](../games/tpt/layer-shown-runtime-probe.cjs).

## 검증 범위

`p,b,g,t,e,s,sb,sg,h,q,o,ss,m,ba,ps` 초반 15개 등록 계층의 **원본 `layerShown` 함수 자체를 AST에서 추출**한 뒤, 사전 정의한 해금/업그레이드/마일스톤 상태 7종에 직접 실행했다. 총 **15 × 7 = 105개 원본 Boolean 결과**를 기록한다. helper `hasUpgrade`, `hasMilestone`은 입력 상태별 지정값만 true를 반환하도록 스텁으로 구성했다. `player.*.unlocked` 또한 테스트 상태로 주입한다.

| 상태 | layerShown=true인 계층 |
|---|---|
| 초기 상태 | p |
| p 해금만 지정 | p, b, g |
| b 해금만 지정 | p, t |
| p·b·g 지정 | p, b, g, t, e, s |
| p·b·g·t·e·s 지정 | p, b, g, t, e, s, sb, q |
| q·ss만 지정 | p, ba |
| 초기 15개 전부 지정 + q 마일스톤4 + q 강화33 + selection 활성 | 15개 전부 |

실행 결과는 다음 원본 선언과 일치한다: `b`와 `g`는 `player.p.unlocked`, `t`는 `player.b.unlocked`, `e`는 `player.b.unlocked && player.g.unlocked`, `s`는 `player.g.unlocked`를 표시 조건으로 쓴다. 일부 후기 표시 조건은 다른 마일스톤·강화·분기와 합쳐진다.

## 해석과 설계 활용

1. `layerShown`은 **표시 여부 판정**이지 정상 플레이에서 해당 상태까지 도달 가능한지 증명하는 게임 진행 경로가 아니다. 예를 들어 비정상적으로 `b`만 unlocked로 주입하면 t 표시가 true일 수 있고, `q`와 `ss`만 unlocked로 지정하면 ba의 표시가 true가 된다. 이는 실제 게임이 그러한 상태를 허용한다고 주장하는 것이 아니다.
2. 실제 해금 분석은 `layerShown` 외에 `canReset`, `onPrestige`, `doReset`, 업그레이드 비용 및 마일스톤 달성 조건을 결합해야 한다.
3. 향후 UI와 밸런싱에 적용할 때 `표시`/ `획득 가능`/ `구매 가능`/ `실제 획득`을 분리하여 검증한다.

본 실험은 초반 15개 중 7개 상태에 한정되고, 나머지 계층·콜백 전체·저장 호환·종단 플레이를 검증하지 않았다. 기존 정규화 및 자동 밸런싱 적합성 수치는 변경하지 않는다.
