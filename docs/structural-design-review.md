# 성장구조 설계안 일괄 검수 파이프라인

`python -m balance.structural_design_review balance/examples/structural-content-coverage.json --output /tmp/design-review.json`

합성 A/B/C 후보 탐색에서 **목표시간 통과 → 신규 구조 객체의 실제 행동·달성 관측 → 정적 선행조건 그래프에 순환 없음 → 선정 JSON 패키지의 재실행 이벤트/시간 오차 일치**를 하나의 실행으로 확인한다. 기존 4개 독립 도구를 재사용하며, 출력에는 각 단계의 상세 근거를 보존한다.

다음 조건이면 `ready_for_user_review=false`, `package=null`: 목표시간/신규 콘텐츠 사용 조건을 모두 통과한 후보가 없거나, 최종 선정 설계안의 정적 의존성에 순환이 있거나 재실행 결과가 다름. 유한 시뮬레이션에서 미관측이라고 무용한 콘텐츠라고 단정하지 않는다.

`ready_for_user_review=true`는 기획자가 **검토할 수 있는 합성 초안**임을 뜻한다. 원본 6게임 패리티, 게임 전체 경제적 최적성, 실제 인간의 28일 완료 경험, 자동 승인·사용자 게임 적용을 뜻하지 않는다. `user_approved=false`, `applied=false`, `original_game_parity_verified=false`.

테스트: `python -m unittest discover -s tests -p 'test_structural_design_review.py' -v`.
