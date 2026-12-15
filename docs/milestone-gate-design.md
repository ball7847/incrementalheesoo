# P6 시제품 — 목표시간 기반 신규 마일스톤 해금 임계값 추천

`balance.milestone_gate_design.recommend_milestone_gate(spec)`는 **사용자가 제공한 후보 임계값** 중, 지정한 재화의 flag-only 마일스톤이 목표 시간창에 처음 도달하는 값을 검증한다.

입력: 기존 가상 경제 `economy`, 새로운 milestone ID와 해당 통화, 최대100개 후보 가격/임계값, 목표 시각, 양방향 허용 오차, 실행 시간과 틱. 후보마다 기존 `engine.run`의 idle 고정 틱 시뮬레이션으로 계산한다. 도달을 관측 못하면 `unlock_seconds=null`, 적격이 없으면 `recommended_milestone=null`이다. 시나리오의 틱수는 후보당 10만 이하로 제한한다.

예: ore 생산율2/s, 후보 해금량 3/6/8/12, 목표4s±0s → 기존 고정틱 시뮬레이션에서 threshold8이 정확히 4s에 해금되는 후보로 선택된다. 이는 **합성 게임 예시**이며 실제 6게임의 마일스톤이나 신규 콘텐츠 권고 적격성을 증명하지 않는다.

제약: 효과는 flag-only이며 새 층의 보상/생산율 변경/자동화/환생 초기화와 함께 최적화하지 않는다. 후보 목록을 자동으로 생성하거나 최적성 보장을 하지 않는다. 승인 없이 사용자 게임 규칙을 변경하지 않는다.

테스트: `python -m unittest tests.test_milestone_gate_design -v`. 다음은 P3 fast jump/다중 목표/레이어 선행조건·보존 행렬/원본 근거 게이트를 연동.
