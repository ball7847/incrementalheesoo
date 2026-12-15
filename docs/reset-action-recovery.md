# 합성 환생 직후 액션 레벨 회복시간

검증된 실제 환생 순간부터 **다음 환생 이전** (또는 시뮬레이션 종료)에, 환생 직전 액션 레벨이 다시 도달하는 최초 구매 이벤트를 찾는다. 수동 구매와 자동 구매의 실제 `level` 관측만 인정한다. 기존 레벨 보존은 0초. 미회복은 `censored_by_next_reset` 또는 `right_censored_at_horizon`이며 회복시간을 임의로 0이나 무한대로 채우지 않는다. 정책 불합격은 `null`.

`post_reset_action_recovery`를 런타임과 정책별 환생 보고서에 전달한다. 이 지표는 **생산률/재화/실제 게임 성장력 복구시간과 다르다**. 현실 플레이·원본 게임 해금/환생 시간으로 해석하지 않는다.

`python -m unittest discover -s tests -p 'test_reset_action_recovery.py' -v`.
