# Prestige Tree Rewritten — 공식 Chromium 최초 Prestige와 p11 연속성

## 출처 및 실행 조건

고정 원본 [Jacorb90/Prestige-Tree commit cec9198](https://github.com/jacorb90/Prestige-Tree/tree/cec9198c8ce9a5c6d107179871cbe84fab92ae0d)을 Chromium에서 직접 실행했다. 출처 파일14개 중 **13개는 배포 원본과 SHA-256 일치**, `index.html`은 배포본과 고정 GitHub 커밋의 바이트가 다르다. 이 기존 차이를 명시해 두고 허용하며, 나머지 13개 중 추가 불일치가 발생하면 즉시 실패시킨다.

- 배포 `index.html` SHA-256: `7b9354798edd239ec7f9e0feae73cf0e630a98e5c537382c704bcedffd3f994c`.
- 고정 GitHub `index.html` SHA-256: `5264d5f5849befaaa4cccf1a5de4230a57934fd833dcdc1d2732ebda4bf7d4b4`.
- 원본 HTML의 Vue 2.6.12는 GitHub CI에서 정확한 동일 npm 패키지 파일로 제공해 외부 CDN 접속 영향을 배제했다. 게임 원본 JS는 편집하지 않았다.
- 원본 최초 플레이 상태 `modInfo.initialStartPoints = Decimal(10)`을 확인했다. 브라우저의 50ms 원본 `setInterval` 게임 루프를 포착해 정수 시간으로 구동하고 `doReset('p')`, `buyUpg('p',11)`를 **원본 함수 그대로 호출**했다. UI 버튼을 클릭한 실험은 아니다.

[실행기](../games/tpt/first-p11-browser.cjs) · [동결 관측](../games/tpt/first-p11-browser-summary.json) · [최초 성공한 GitHub CI](https://github.com/ball7847/incrementalheesoo/actions/runs/48802326525).

## 실제 브라우저 관측

| 정책 | 첫 Prestige | p11 구매 시각 | 두 번째 Prestige 가능 최초 시각 | 25초 P 잔액 | 25초 Points |
|---|---:|---:|---:|---:|---:|
| 즉시 p11 구매 | 0초 | 0초 | **10.05초** | 0 | 25.00000000000022 |
| 2초 지연 p11 | 0초 | 2초 | **12.05초** | 0 | 23.000000000000192 |
| p11 구매 안 함 | 0초 | 없음 | **미도달(null)** | 1 | 0 |

- 두 번째 Prestige는 **구매 가능 조건만 처음 참이 된 상태**다. 표의 정책들은 두 번째 `doReset('p')`를 호출하지 않았으므로, 25초 뒤 P 잔액이 0인 것은 정상이다. 오히려 `P1`을 p11 업그레이드 비용으로 사용했음을 보여 준다.
- p11 없는 정책은 Points 생산률0으로 남아 25초 내 두 번째 Prestige를 달성하지 못했다. 25초 이후 영구히 불가능하다는 주장으로 확대하지 않는다.
- **한 틱 지연의 구체적인 원본 상태**: 공식 Chromium 10.00초의 Points는 `10.000000000000007`로 이미 요구 10 이상이지만 `canReset('p')=false`였다. 12.00초 지연 구매에서도 Points는 똑같이 `10.000000000000007`이고 reset 허가는 false다. 다음 50ms tick(10.05/12.05초)에는 true로 전환된다. 원본 `js/game.js` 타이머는 `updateTemp()`를 먼저 계산한 뒤 `gameLoop(diff)`에서 Points를 적립한다. `canReset()`은 `tmp[layer].baseAmount`를 사용하므로 **이미 증가한 플레이어 Points와 다음 tick에 갱신되는 temp 요구 판정이 한 틱 어긋나는 것**이 관측된다. 임의 소수 오차 완화로 해결해서는 안 된다. 기존 원본 부분 모델은 이 원본 전체 틱 순서를 완전히 재현하지 못해 0.05초 차이가 생겼다.
- 이전 [부분 원본 VM 0.05초 실험](../games/tpt/first-p11-clock-sensitivity-samples.json)에서 즉시/2초 구매의 목표 시각은 10.0/12.0초였다. 실제 원본 Chromium의 전체 50ms `setInterval`·`updateTemp`·`gameLoop` 호출에서는 **각 0.05초(1틱) 늦었다**. 원인은 원본 통합 갱신 순서와 부분 모델의 차이일 가능성이 있으나, 각 하위 함수의 기여도를 분리 측정하지 않았으므로 원인을 단정하지 않는다.
- 상대오차·구매 상태·이벤트 시각을 고정한 [회귀 게이트](../games/tpt/first-p11-browser.cjs)는 브라우저에서 다시 실행한 결과와 대조한다. 0.05초의 틱 오차가 플레이어 행동 시점과 중요한 구매 가능 이벤트를 바꿀 수 있으므로, **부분 VM 수치를 정상 브라우저 시간으로 승격하지 않아야 한다**.

## 성숙도/활용 범위

**원본 시작 상태부터 첫 P 지급→첫 p11 구매→두 번째 Prestige 가능 시점까지 실게임 엔진으로 연결된 통합 성장 근거**다. 다만 구매/리셋 동작은 함수 직접 호출이며 실제 UI 클릭과 저장·오프라인/사람 평균 조작시간은 빠져 있다. 따라서 우선 **E3/M2 성격의 독립 브라우저 교차 검증 근거**로 취급하며, 별도 UI·틱 순서 교차검증 전 M3 최종 인증이나 자동 밸런싱 적격으로 올리지 않는다.

다음은 원본 UI p11 클릭, 두 번째 실제 Prestige 리셋, 0.05초 지연을 만드는 갱신 단계 교차대조, 실제 시간 간격/오프라인을 검증하는 것이다.
