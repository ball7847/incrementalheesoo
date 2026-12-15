# 자동화 4단계 실제 관측 — 합성 정책별 비교

**해금 → 구매/무료획득 → 활성화 → 최초 실제 자동 구매**를 서로 다른 단계로 기록한다. 런타임이 생성한 이벤트만 사용하고 선언된 `requires`만으로 해금 시간이나 첫 실행 시간을 만들지 않는다. 정책이 기간 내 도달하지 못한 단계는 `null`과 `right_censored_at_game_seconds`로 표현한다. 리셋 때문에 구매/활성 상태가 다시 사라질 수 있으며, **최초 단계 시각은 영구 보존의 근거가 아니다**.

`python -m balance.automation_stage_portfolio_audit balance/examples/automation-stage-policy-audit.json` 혹은 로컬 웹 앱 '자동화 4단계 정책별 관측' 모드에서 비교한다. 미실행/무효 정책은 단계 관측 전체를 `null`로 둔다. 자동 구매 횟수가 많다고 실제 수동 클릭이 줄었다는 인과 결론을 만들지 않으며 원본 게임의 자동화 시각을 인증하지 않는다.
