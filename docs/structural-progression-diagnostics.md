# 성장구조 진단: 레이어/마일스톤/환생/자동화의 실제 발생 사건

`python -m balance.structural_progression_diagnostics balance/examples/structural-progression-diagnostic.json --output /tmp/progression.json`

합성 구조 시나리오의 단일 실행 결과를 조사해 레이어별 해금, 마일스톤 달성, 반복 환생 시각/구간, 자동화 해금→획득→활성→속도 강화→발동의 첫 사건, 발동 시도와 구매 성공 횟수, 성공률, 체크포인트 상태를 분리 보고한다. 초기 출발→첫 환생 시간과 이후 환생 사이 구간시간을 혼동하지 않는다.

**미발생은 불가능/불필요 콘텐츠의 증명이 아니다.** 유한 horizon에서 미관측된 레이어/자동화는 `right_censored` 또는 `unlock_unobserved_by_horizon`로 표시한다. 자동화 활성 후 만료 주기가 도래하지 않은 상태와 도래했으나 자원/레벨 부족인 상태도 구분. 실제 인간 수동 조작 감소량, 오프라인 시계, 원본 게임 장기 패리티는 추정하지 않는다.

검증: `python -m unittest discover -s tests -p 'test_structural_progression_diagnostics.py' -v`.
