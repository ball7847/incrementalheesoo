# TPT 원본 Vue 화면 조작: 첫 Prestige → p11 → 두 번째 Prestige

## 원본 실행

- [고정 Prestige Tree 원본 커밋](https://github.com/jacorb90/Prestige-Tree/tree/cec9198c8ce9a5c6d107179871cbe84fab92ae0d), first-party JS/HTML 14개 중 13개 해시 배포와 일치, 기존 `index.html` 배포/원본 SHA 불일치는 명시한 상태.
- 외부 Vue 2.6.12는 원본 버전 그대로 로컬 제공. 원본 HTML/DOM을 Chromium에서 로딩하고, 새 플레이 Points 10·P0에서 **화면 P 트리 노드 → 화면 Prestige 리셋 버튼 → 화면 Begin 업그레이드 버튼 → 화면 두 번째 Prestige 리셋 버튼**을 실제 `click()`으로 수행했다.
- 50ms 원본 `gameLoop` 이벤트를 가상 Date.now 밀리초로 수동 구동. 플레이어 재화·레벨·업그레이드를 임의로 주입하지 않았다. 이 게임 내 정책의 클릭 시점은 정확한 가상 게임초이며 실제 사람의 입력 빈도나 벽시계 플레이 시간은 아니다.
- [실행기](../games/tpt/tpt-native-ui-prestige.cjs) · [3정책 결과 동결](../games/tpt/tpt-native-ui-two-prestige-summary.json) · [최초 독립 브라우저 CI](https://github.com/ball7847/incrementalheesoo/actions/runs/48806132017).

## 구매 정책과 원본 결과

| 정책 | 첫 Prestige UI 클릭 | p11 화면 구매 | 두 번째 Prestige 가능 | 두 번째 Prestige UI 클릭 후 상태 |
|---|---:|---:|---:|---|
| p11 즉시 | 0초 | 0초 | 10.05초 | Points=0, P=1, p11 유지 |
| p11 2초 지연 | 0초 | 2초 | 12.05초 | Points=0, P=1, p11 유지 |
| p11 미구매 | 0초 | 없음 | 25초 내 미관측(null) | Points=0, P=1, p11 없음 |

두 번째 Prestige UI는 `canReset('p')`이 참이 되는 첫 50ms 틱 이후에 원본 Vue UI로 갱신되어 `button.p.reset` 클릭이 성공했다. 첫 Prestige로 얻은 P 1개를 p11 구매에 소비한 다음, 두 번째 Prestige로 다시 P 1개를 획득하고 Points는 초기화하는 전이를 화면 조작으로 확인했다.

기존 [함수 직접 호출 Chromium](./tpt-first-p11-original-chromium-20261211.md)의 10.05초/12.05초 결과와 일치한다. p11 미구매 시 해당 시간 안에 Points 생산이 열리지 않는 것도 일치한다.

## 갱신 순서와 모델 평가

원본 `updateTemp()`가 `gameLoop(diff)`에서 Points를 늘리기 전에 먼저 실행되므로, 표시/허용 캐시가 한 50ms 늦게 갱신된다. 실제 10.00초 Points가 10 이상이어도 reset 버튼은 한 틱 더 필요했다. 따라서 부분 VM의 10.00초/12.00초 재현은 **원본 UI 목표시점과 0.05초 차이**가 발생한다. 해당 차이를 임의 반올림하거나 더 높은 모델 검증으로 승격하지 않는다.

**증거 분류**: 초기 상태에서 첫 P 보상→원본 UI p11 구매→실제 두 번째 P 리셋까지 정상 원본 연속 경로이며 UI 교차검증 강도가 증가했다. 다만 검증 시각은 인위적 50ms 가상 스케줄러이고, 저장/오프라인·다른 행동 정책·전체 게임·초반 이후 계층 해금은 미검증이다. 첫 성장 구간의 독립 E4/M3 인증은 별도 엄격 감사 후에만 확정한다. `model_level=M3-candidate`, 자동 밸런싱 적격은 false.

[회귀 CI](../.github/workflows/tpt-native-ui-prestige.yml)에서 새 원본 Chromium 실행 결과와 동결 3개 정책의 목표 시각/실제 리셋 값을 엄격 비교한다.
