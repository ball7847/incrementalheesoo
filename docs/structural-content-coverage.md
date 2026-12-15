# 신규 콘텐츠의 실제 사용 여부 별도 검증

`python -m balance.structural_content_coverage balance/examples/structural-content-coverage.json`

기존 구조 설계 포트폴리오가 시간 목표에 적격 판정을 내린 후보라고 해도 **새로 생성한 콘텐츠가 플레이 과정에서 이용됐다는 뜻은 아니다.** 각 정책의 시뮬레이션 이벤트에서 신규 마일스톤의 달성(`milestone`), 신규 레이어 해금(`layer_unlock`), 신규 자동화의 실제 행동(`automatic_action`), 신규 환생 실행(`scheduled_reset` 또는 `automatic_reset`)을 확인한다. 자동화 unlock/purchase/activation은 실제 자동 구매 성공과 구분하며 상세 단계도 보존한다.

추가된 신규 콘텐츠가 하나라도 미실행인 후보는 `goal_and_added_content_qualified=false`로 두고, 별도의 `coverage_recommended_id` Pareto를 계산한다. 기존 포트폴리오 결과의 `recommended_id`를 조작하거나 기존 사용자 게임에 자동 적용하지 않는다.

**제한:** 기존 객체 변경, 신규 재화 및 신규 생산기의 사용·효율은 이 감사의 범위 밖이다. 가상 기간의 미관측은 미래의 영구 미사용 증명이 아니다. 소스 게임의 전체 자동화 패리티, 현실 플레이 시간도 인증하지 않는다.

검증: `python -m unittest discover -s tests -p 'test_structural_content_coverage.py' -v`.
