# 실제 TPT 원본 Vue UI 50ms 임계값 경계 체크포인트

이 실험은 2026-12-14에 확인한 **동결된 기존 UI vs 부분 VM 0.05초 불일치**를 분석하기 위해 새로 설계한 원본 브라우저 직접 실행이다.

고정 원본은 공식 GitHub 커밋 `cec9198c8ce9a5c6d107179871cbe84fab92ae0d`, Vue 2.6.12, Chromium, `gameLoop(diff)`가 있는 50ms 원본 게임 루프다. 스크립트는 **원본에서 실제로 보이는 P 트리/Prestige 버튼/p11 Begin 업그레이드/두 번째 Prestige 버튼을 클릭**한다.

- 즉시 p11 구매 정책: 10.00/10.05게임초를 포함하는 경계의 직전 틱·직후 틱·Vue 렌더 직후 상태를 기록한다.
- 2초 지연 p11 정책: 12.00/12.05게임초를 포함하는 경계를 동일하게 기록한다.
- 각 시점의 `player.points`, `tmp.pointGen`, `getPointGen()`, `canReset('p')`, `tmp.p.canReset`, 표시된 Prestige 버튼의 잠김 상태를 기록한다.
- CI는 기존 [동결된 UI 목표시간](../games/tpt/tpt-native-ui-two-prestige-summary.json) 10.05/12.05초와 일치해야 성공한다.

재현: [전용 Actions 워크플로](../.github/workflows/tpt-original-ui-50ms-boundary.yml)에서 소스 핀 고정 후 실행하고, `tpt-original-ui-boundary-50ms.json` 아티팩트를 보존한다.

**주의:** 이 문서만으로 실제 결과를 확정하지 않는다. CI 성공 및 아티팩트 검토 뒤 어떤 내부 값이 먼저 갱신됐는지를 판정해야 한다. 원본 부분 VM과 브라우저 UI가 한 틱 차이 난다는 기존 자료 외에, 화면 갱신/임시 캐시/리셋 자격을 완전히 분리한 인과관계는 아직 입증되지 않았다.

테스트가 원본 E4/M3 구간 수를 자동으로 올리지 않는다. 사용자가 실제 플레이한 벽시계 시간, 공개 배포 index.html과 원본 GitHub 핀의 동등성, 모든 게임 정책 및 계층 최적성도 범위 밖이다.
