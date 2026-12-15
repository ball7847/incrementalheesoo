# Shark 원본 자동화 타이머 공식의 독립 재생 도구

`balance/shark_source_clock_trace.py`는 `js/calc.js`의 원본 자동화 시계 공식만 분리한 **원본 동작을 참고한 표본 계산기**다. 23개 자동화의 주기/감소율/최대 레벨·최소30FPS 간격은 저장된 원본 고정 커밋 기록에서 읽는다. 최초 해금 조건과 발동시 실제 구매 효과를 자체적으로 계산하지 않는다.

필수 JSON: `automation_id`, `initial_level`, `initial_enabled`, `initial_unlocked`, `steps`. 각 step에는 `dt`가 필요하고 `enabled`, `unlocked`, `level`, `omni_god`를 선택적으로 선언해 상태를 변경한다. 결과에 호출별 원본 시계 누적/잔여시간·시간 간격·이번 `calc(dt)`의 발동 횟수(0/1)·총 발동 횟수를 출력한다.

원본 코드의 `if (t>=s) { t%=s; trigger(); }`는 반복 루프가 아니다. 따라서 큰 `dt`를 넣어도 한 호출에 한 번만 발동하고 남은 시간은 나머지 연산으로 유지한다. 토글 OFF/원본 해금조건 실패 시 타이머=0, `omni.god` 일시 정지 시 타이머 유지. 이 특징이 기존 범용 엔진의 정확한 틱 주기 실행과 다른 지점이다.

Python의 부동소수점 `float`는 원본 JS `Number`를 표현하려는 선택이며, 원본 VM 실행 전체의 데이터/시간 일치 인증은 아니다. 원본을 직접 실행한 근거는 별도 `games/shark/automation-clock-source-probe.cjs`와 SHA-256 검증이 담당한다. 재생 도구 결과의 `full_original_calc_executed=false`와 `source_full_game_parity_certified=false`를 유지한다.

예시: `python -m balance.shark_source_clock_trace clock.json --output clock-trace.json` (프로젝트 내 원본 자동화 레지스트리 JSON 필요). 테스트: `python -m unittest tests.test_shark_source_clock_trace -v`. 자동화 최초 해금/구매/활성/실행 시각을 생성·추정하는 도구가 아니다.
