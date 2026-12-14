# Calculator Evolution — 원본 Chromium 33ms 프로그램 스케줄 5정책

## 원본 검증

공식 [Calculator Evolution 1.1.37 GitHub 원본](https://github.com/Spotky1004/Calculator-Evolution/tree/5915cc2917923b8c7c5e646c5304a7ae9db3379f) 첫 페이지 HTML/JS 13개 소스 파일의 SHA-256을 공개 배포 관측값과 대조했다. 상태 주입 없이 새 플레이어 `Number=0`, `Money=0`, `Base=2`, `Digits=1`, Shop 레벨 모두 0으로 시작했다.

실제 Chromium HTML의 `Increment.exe`(0), `Mine.exe`(1), `Memory.exe`(2) DOM onclick을 사용하고, 원본 `scripts/loop.js`의 **33ms interval 원본 콜백**을 가상 Date 시계에 따라 2,700번 호출했다. 5개 정책 각각 90개 체크포인트를 기록했다. 단순 가상 시계에서 2,700×0.033=**89.1 게임초**이며 사람 실제 플레이시간이 아니다. 프로그램 전환을 사용하는 정책은 매30틱≈0.99게임초에 다음 프로그램을 선택했다.

[재현 코드](../games/ce/program-schedules-browser.cjs) · [실측 JSON 동결](../games/ce/program-schedules-browser-summary.json) · [첫 원본 성공 CI](https://github.com/ball7847/incrementalheesoo/actions/runs/49190799690).

## 관측 결과

| 원본 클릭 정책 | Money가 처음 양수가 된 게임초 | 최초 Digits2 | 89.1초 Money | 89.1초 Number / Digits |
|---|---:|---:|---:|---|
| 모든 프로그램 중단 | 미관측 | 미관측 | 0 | 0 / 1 |
| Increment만 유지 | 미관측 | 미관측 | 0 | 1 / 1 |
| Mine만 유지 | 미관측 | 미관측 | 0 | 0 / 1 |
| Increment ↔ Mine 매30틱 교대 | **1.023초** | 미관측 | **0.00148467** | 1 / 1 |
| Increment → Memory → Mine 순환 | **2.013초** | **3.993초** | **0.00506385** | 0 / 5 |

**설계상 의미**: 원본 시작값에서 Increment만 유지하면 숫자1까지 증가하더라도 Mine 프로그램이 가동되지 않아 실제 Money는 0이다. Mine만 켜 두면 초기 Number가0이므로 생산이 시작되지 않는다. 서로 다른 기능을 조합할 때만 Money 생산이 관측되었다. 세 가지 프로그램을 순환한 정책은 Memory에 의해 Digits5까지 해금됐고, 89.1초 시점 Money가 단순 Increment/Mine 교대 정책보다 증가했다.

확인한 두 생산 정책의 Money 비율은 `0.00506385 / 0.00148467 ≈ 3.41배`다. 하지만 이는 **매30틱 교대하는 지정된 두 행동 정책의 결과**다. 초기 CPU/Base 업그레이드를 직접 구매하는 정책은 이번에 수행하지 않았으며, 특정 프로그램 순서가 모든 가능한 정책에서 최적이라는 증거가 아니다.

원본의 정확한 33ms 주기, 프로그램 활성화 상태 제한, `calcAll(dt)`, 별도 20초 자동 저장/외부 폰트/스타일, 브라우저 배경 타이머 등은 실제 사람 플레이와 다를 수 있다. 입력/생산은 **고정 가상 소스 콜백**으로 측정했다. 89.1초 이후 첫 CPU/Base 비용 도달, Reboot/RP→Quantum의 전체 정상 성장·오프라인/저장 연속성은 미검증이다.

따라서 실제 원본 브라우저에서 수행한 **M2 제한 프로그램 교차검증**으로 보존한다. 공식 E4/M3 성장 구간 수(현재2개)와 자동 밸런싱 적격(0개)은 증가하지 않는다.
