# Calculator Evolution 원본 Program 운용 299.97게임초 연장 실험

[원본 실행 스크립트](../games/ce/original-program-300s-browser.cjs) · [CI](../.github/workflows/ce-original-program-300s.yml)

고정된 공식 Calculator Evolution 소스 커밋 5915cc2917923b8c7c5e646c5304a7ae9db3379f의 최초 HTML/JS 13파일 SHA-256 일치를 확인한다. 신규 Number0/Money0/Base2/Digits1 상태의 Chromium 원본에서 33ms 게임 루프 calcAll(dt) 및 실제 Program HTML activeProgram(n) 버튼을 사용한다.

기존 [89.1초 원본 5정책](../games/ce/program-schedules-browser-summary.json)의 두 정책인 alternate-inc-mine과 rotate-inc-memory-mine만 연장한다. 각 정책의 원본 버튼 전환 간격은 30틱(0.99게임초), 총 303×30=9,090틱, **299.97 가상 게임초**, 정책당 303개 체크포인트다.

첫 **89.1게임초** 체크포인트와 프로그램 전환 횟수, Money/Digits 최초 변화의 관측 여부가 기존 고정 원본 데이터와 일치해야 한다. 처음 89.1초 내 도달하지 못한 목표의 사건 시간이 후반에 발생하면 null을 영원한 실패로 판단하지 않고 관측 종료 이후 도달한 것으로 구분한다.

## 질문

- 처음 89.1초의 Money/Digits 증가가 이후 생산량, Number, Base/Digits 성장으로 어떻게 이어지는가?
- Increment/Mine 2프로그램 교대와 Increment/Memory/Mine 3프로그램 순환의 동일한 종료시간 성과는 어떻게 다른가?
- 최초 Money 양수나 Digits2 미관측 정책은 299.97초 확대 관측에서도 미도달인가?

이번 실험은 원본 HTML+JS의 가상 33ms 틱과 정책별 DOM 입력 **M2 제한 관측**이며, CPU/기수 추가 구매, 웹 저장/오프라인, 사용자가 직접 클릭한 시간, 장기 전체 플레이, 전역 최적 정책까지 검증하지 않는다. 원본 실험 수치는 CI 확인 후 확정하며 자동 밸런스 적격0·범위 제한 E4/M3 인증 2구간을 유지한다.
