# Shark 원본 자동화와 범용 next_due의 패리티 반례

동일한 **총 합성 dt=2.6초**를 원본 시계 함수에 어떤 순서로 전달했느냐에 따라 자동 발동 횟수가 달라지는 반례를 테스트한다.

| 실행 형태 | 입력 시계 구간 | 자동화 타이머 발동 횟수 |
|---|---|---|
| Shark source clock 1회 | calc(2.6) | 1 |
| Shark source clock 5회 | calc(0.5), calc(0.5), calc(0.5), calc(0.5), calc(0.6) | 2 |
| 범용 가상 정밀 자동화 | 0.1초 틱, interval1초, 기간2.6초 | 2 |

원본 `js/calc.js`에서 `if(t>=s) {t%=s;trigger()}`가 `while`이 아니라는 코드를 **원본 SHA 고정 VM 직접 실행**(`games/shark/automation-clock-source-probe.cjs`)으로 별도 검증했다. Python `shark_source_clock_trace` 재생 함수로 해당 특성을 검증 가능한 입력/출력으로 표현한다.

**주의:** 이 반례에서 원본의 `trigger()` 실제 경제적 효과와 범용 `purchase_action`의 효과는 다르다. 비교한 것은 발동 횟수이지 최종 게임 경제 상태나 원본 정상 플레이의 전체 자동화 결과가 아니다. 원본 루프의 호출 간격(브라우저 프레임, 실제 오프라인 정책)을 확인하지 않고 'Shark 28일을 28×86400초의 일정 틱으로 돌려도 동일하다'고 주장해서는 안 된다.

이 반례를 향후 P1→P2 원본 자동화 변환 안전 게이트로 활용한다. 현재 `generic_automation_full_source_parity_verified=false` 및 `automatic_balance_ready=false`.

실행: `python -m balance.shark_clock_parity_counterexample --output /tmp/shark-clock-counterexample.json`. 단위: `python -m unittest tests.test_shark_clock_parity_counterexample -v`.
