# Calculator Evolution 공식 원본 프로그램 일정 비교 (2026-12-14)

## 실측 근거

[공식 Calculator Evolution 고정 소스](https://github.com/Spotky1004/Calculator-Evolution/tree/5915cc2917923b8c7c5e646c5304a7ae9db3379f) 비교 커밋 `5915cc2917923b8c7c5e646c5304a7ae9db3379f`의 첫 페이지 13개 파일을 기록된 배포 SHA-256으로 전부 확인하고 Chromium에서 원본 프로그램 버튼과 게임 `calcAll(dt)` 콜백을 호출한 결과다. [고정 수치 JSON](../games/ce/program-schedules-browser-summary.json) · [원본 실행 코드](../games/ce/program-schedules-browser.cjs) · [성공한 첫 원본 CI](https://github.com/ball7847/incrementalheesoo/actions/runs/49190799690).

각 독립 정책은 원본 초기 Number 0/Money 0/Base 2/Digits 1에서 시작한다. 프로그램 0·1·2의 원본 HTML `onclick=activeProgram(...)`을 클릭했으며, 33ms 가상 시계로 원본 콜백을 **2700틱(89.1 게임초)** 실행한다. 정책마다 90개 시점 체크포인트가 아티팩트에 있다. 수동 입력과 저장/오프라인, 외부 자원/수치 주입은 다르며 원본 자원과 수치는 주입하지 않았다.

## 관측 결과

| 89.1 게임초 정책 | 최초 Money 양수 | 최초 Digits 2 이상 | 종료 Number | 종료 Money | 종료 Digits |
|---|---:|---:|---:|---:|---:|
| 아무 프로그램 없음 | 미관측 | 미관측 | 0 | 0 | 1 |
| Increment만 | 미관측 | 미관측 | 1 | 0 | 1 |
| Mine만 | 미관측 | 미관측 | 0 | 0 | 1 |
| Increment/Mine 교대 | **1.023초** | 미관측 | 1 | 0.00148467 | 1 |
| Increment/Memory/Mine 순환 | 2.013초 | **3.993초** | 0 | **0.00506385** | **5** |

원본 버튼 클릭 이벤트 횟수는 각각 0, 1, 1, 90, 90번이다. 프로그램의 교대는 **30틱 간격(약 0.99 게임초)**이었다. 원본에서는 중간 생산 단계를 통해서만 Money와 Digit 증가가 관측되었으므로 같은 종료 시각이라도 프로그램 일정 정책에 따라 진행 구간이 달랐다. 그러나 이것은 실험한 5정책에 한정되며 CPU/Base 구입 정책의 최적성 또는 전체 성장 순위를 뜻하지 않는다.

## 검증 범위 및 미확인

- 이것은 **M2 원본 브라우저 제한 정책 실험**이며 사람 실제 플레이 시간/화면 사용성/모든 업데이트/저장·오프라인/후반 해금과 연산기의 전체 정확성을 인증하지 않는다.
- `89.1`은 정확히 `2700×0.033`으로 계산된 가상 게임초다.
- 최초 Money 양수/최초 Digit2 미관측은 해당 정책·관측 구간의 `null`이지 도달 불가능이라는 뜻이 아니다.
- 첫 CI의 전용 실행 로그에는 [아티팩트 16707653117](https://github.com/ball7847/incrementalheesoo/actions/runs/49190799690/artifacts/16707653117)이 있으며 동결 JSON은 화면 요약을 기계 판독 형식으로 재정리했다. 후속 원본 CI가 수치 회귀를 검사한다.
- 공식 E4/M3 인증 구간 수는 여전히 2개, 엄격 자동 밸런싱 적격은 0개다.
