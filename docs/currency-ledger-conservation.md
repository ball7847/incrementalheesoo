# 합성 재화 원장 정합성

`reconcile_currency_ledger(initial, final, ledger)`는 **각 재화에 대해 정확히** 다음을 검사한다:

`final = initial + produced + reset_reward - spent_manual - spent_automatic - spent_layer - spent_automation - spent_speed - reset_wiped`.

처음 및 마지막 재화 목록 불일치, 누락/알 수 없는 흐름 종류, 음수·무한·NaN 흐름, 잔액 불일치는 즉시 ValueError다. 허용오차로 불일치를 숨기지 않는다. `reset_wiped`는 구매 지출에 포함하지 않는다. 하드캡 후 실제로 유입된 순생산만 `produced`로 더한다.

자동화 생명주기 런타임의 `currency_conservation`, 포트폴리오의 정책별 `currency_conservation`/`terminal_balances`가 비교 가능한 근거를 제공한다. 미실행/예산 초과 정책은 `null`이다. 이 검수는 **합성 경제의 회계 일관성**을 뜻하며 실제 게임의 생산·소비 이벤트나 원본 게임 동등성은 증명하지 않는다.

재현: `python -m unittest discover -s tests -p 'test_currency_ledger_conservation.py' -v`.
