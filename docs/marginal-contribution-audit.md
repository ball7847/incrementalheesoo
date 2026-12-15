# 신규 콘텐츠 한 항목 제거 비교 — 한정 합성 기여도

`python -m balance.marginal_contribution_audit balance/examples/structural-design-portfolio.json`

`python -m balance.structural_web_app --port 8766`에서 '콘텐츠 한 항목 제거 비교' 선택.

동일한 정책·게임초 종료 시점에서 **전체 후보 − 해당 변경 하나를 뺀 후보**의 종단 재화, 수동 시도, 자동 실행, 목표 이벤트 시간을 비교한다. 결과의 양수·음수는 '존재하는 콘텐츠의 우열'이 아니라 두 가상 시나리오의 관측 차이일 뿐이다. 변동이 없다는 것도 영구적인 무용함의 증거가 아니다.

미관측 목표의 시간 차이는 `null`, 유효하지 않은 의존성 제거 실험은 `invalid_counterfactual_dependency`, 실패한 정책은 `not_evaluated`로 기록한다. `ablate:false`는 계산하지 않고 오류를 발생시킨다. 새로운 재화의 실제 사용 흐름/원본 게임과의 동등성은 아직 이 기능에서 인증하지 않는다.

자동 승인, 직접 게임 수정, 원본 28일 플레이 시간 보정 없음.
