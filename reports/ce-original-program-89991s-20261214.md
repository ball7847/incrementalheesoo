# Calculator Evolution 프로그램 운용 원본 899.91게임초 연장

[원본 Chromium 스크립트](../games/ce/original-program-900s-browser.cjs) · [전용 CI](../.github/workflows/ce-original-program-900s.yml)

공식 Calculator Evolution 고정 SHA `5915cc2917923b8c7c5e646c5304a7ae9db3379f` 원본 13파일 SHA-256 검증, 신규 Number0/Money0/Base2/Digits1, 33ms 원본 `calcAll(dt)` 게임 루프, 실제 HTML `activeProgram(n)` 버튼을 보존한다. 한 프로그램을 30틱(0.99게임초) 실행하고 다음 프로그램으로 전환하는 두 고정 스케줄을 독립 Chromium 게임 2개에서 실행한다. **909×30=27,270틱, 899.91게임초**.

| 정책 | 원본 버튼 교체 순서 |
|---|---|
| alternate-inc-mine | Increment → Mine 교대 |
| rotate-inc-memory-mine | Increment → Memory → Mine 순환 |

기존 [299.97게임초 동결 원본](../games/ce/original-program-300s-summary.json)의 **303번째 체크포인트**, Money·Number·Digits·CPUHz·Money/s, 활성 프로그램, 첫 목표 사건 시각과 버튼 전환 횟수를 새 실험에서도 정확히 재현해야 한다. 처음 299.97초에 발생하지 않았던 사건은 899.91초에서 관측되지 않으면 미도달(censored)로 기록하며 최적 플레이 불가로 해석하지 않는다.

## 측정 목표

두 스케줄의 첫 Digits2 시점, 899.91초 시점 Number·Money·Digits·Money/s와 게임의 동적 생산 주기를 원본 관측으로 비교한다. 기수/CPU 추가 구매는 양 정책 모두 의도적으로 하지 않는 고정 실험이므로 모든 사용자가 써야 할 최고의 스케줄이라는 결론은 내리지 않는다.

실험 완료 전 신규 종료값은 확정하지 않으며 원본 Chromium CI 성공 후 해당 값·체크포인트를 불변 JSON으로 기록한다. 이 프로젝트의 M2 원본 브라우저 제한 증거, 정상 사람 소요시간·저장/오프라인 미검증, E4/M3 새 인증 없음, 엄격 자동 밸런싱 적격0 규칙을 유지한다.
