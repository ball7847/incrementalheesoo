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

## 실제 공식 원본 Chromium CI 성공 관측

[원본 실행 CI #49205013297](https://github.com/ball7847/incrementalheesoo/actions/runs/49205013297)은 기존 최초 89.1초와 299.97초 고정 원본 경로를 재현한 뒤 두 정책 899.91초까지 성공했다. [종료·사건 동결 JSON](../games/ce/original-program-900s-summary.json)과 [회귀 테스트](../tests/test_ce_original_program_900s.py)를 추가했다. Chromium에는 신규 프로그램 클릭을 정책별 909번 수행했다.

| 899.91초 원본 결과 | Increment/Mine 교대 | Increment/Memory/Mine 순환 |
|---|---:|---:|
| Money | 0.01498167 | **0.45719289** |
| Number | 1 | **63** |
| Digits | 1 | **6** |
| Money/s | 0.00003333333333333333 | **0.0021** |
| 처음 Money 양수 | 1.023초 | 2.013초 |
| 처음 Digits2 | 미도달 | 3.993초 |
| CPU 추가구매·Base 추가구매 | 0·0 | 0·0 |

같은 899.91게임초에 Money 잔액 비율은 `0.45719289 / 0.01498167 = 30.516817551`배이며 순간 Money/s 비율은 `0.0021 / (1/30000) = 63`배다. 이 결과는 시뮬레이션으로 직접 만든 재화가 아닌 원본 Calculator Evolution 33ms 생산 루프와 원본 프로그램 버튼으로 산출했다.

처음 299.97초에서는 Money 잔액 비율이 약 9.38배였으므로 이 고정 정책들에서는 **추가 관측 구간에서 두 정책 차이가 커졌다.** 다만 이 값은 다른 프로그램 전환 시간/CPU업그레이드 구매/기수 확장 전략의 세계 최적이나 실제 사람이 게임에 걸리는 시간으로 일반화할 수 없다. 원본 M2 제한 실험이며 E4/M3 추가 인증과 자동 밸런스 적격 증가 없음.
