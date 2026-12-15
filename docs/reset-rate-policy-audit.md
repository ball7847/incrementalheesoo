# 합성 환생 생산률 회복 — 정책별 비교 화면

`python -m balance.reset_rate_policy_audit balance/examples/reset-rate-policy-audit.json`

재화별 **환생 직전 유효 명목 생산률**과 다음 틱에서 실제로 계산된 유효 생산률, 최초 회복 초(합성 게임초)·관측 종료·검열 사유를 정책별로 비교한다. 예제는 동일 경제에서 **환생 후 생산기 재구매**와 **재구매 없는 정책**을 나란히 비교한다. 정상적으로 실제 환생이 발생하지 않았으면 `no_reset_observed`, 정책 실행 자체가 불가능하면 `policy_unavailable`로 구분한다. 환생 이전 생산률이 0이면 의미 있는 복구 시각을 발명하지 않는다.

로컬 웹: `python -m balance.structural_web_app --port 8766` 이후 `합성 환생 생산률 복구 비교`. 원본 게임에서 관측한 이벤트와는 분리한다. 재화 하드캡으로 적립이 멈춰도 현재 정의의 유효 **명목 생산률**은 0이 아닐 수 있으므로 순자산 회복시간으로 쓰면 안 된다.

비교 보고서에는 **실제 명시된 후보**만 나타난다. 예제의 `without_reset` 후보는 요청된 환생 콘텐츠가 없어 실행 불가 상태를 `policy_unavailable`로 표시한다. 기본안(baseline)의 별도 결과는 이 요약에서 포함하지 않는다.
