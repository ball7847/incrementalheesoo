# Shark 공식 Chromium 정책 교차 검증 확장

기존 [320초 첫 s2 정책 비교](../reports/shark-first-s2-browser-policy-20261211.md)에 원본 VM 고정 정책 `s1-forever`와 `s1-stop240-s2once`를 **독립 Chromium 원본 HTML 실행**으로 추가한다.

- Shark 공식 원본 56개 SHA-256 검증, fresh initial state, 원본 `loop()` 및 DOM 구매 클릭, 10Hz 행동 예산, 정수 ms 320초.
- 기존 검증: `s1-stop120-s2once` 33개 체크포인트가 원본 VM에 오차1e-8 이내 일치, 첫 s2 188.2초, 30Hz cadence 상태 일치. `no-s1` 정책은 브라우저 320초 미도달.
- 신규: `s1-forever`의 s1을 중단 없이 구매하고 s2는 구매하지 않음; `s1-stop240-s2once`의 s1은 240초까지 구매, 이후 s2 1회 정책. 기존 VM의 두 정책과 각 33 체크포인트에서 Shark 레벨·강화·Prestige 가능 여부 동등성 및 Fish/누적 Fish/Fish/s 상대오차를 검사. 구매 횟수도 비교.
- 각 정책은 완전히 새 브라우저 페이지로 실행한다. 가상 시간은 벽시계 유저 체류 시간이 아니고, AI/자동 클릭 정책은 실제 일반 플레이를 대변하지 않는다.
- [실행기](../games/shark/browser-reference.cjs) · [CI](../.github/workflows/shark-browser-reference.yml). 최초 새 CI 실행 전 결과 미확정; 1e-8 오차 게이트가 실패하면 원인을 분석하며 함부로 기준을 완화하지 않는다.

M2를 기준으로 정책간 독립 원본 교차 검증 근거만 강화한다. M3·자동 밸런스 승격은 모든 필요조건을 별도로 심사한 후 결정한다.
