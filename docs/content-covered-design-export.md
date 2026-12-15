# 적격·실사용 신규 콘텐츠만 독립 JSON 기획안으로 내보내기

`python -m balance.content_covered_design_export balance/examples/structural-content-coverage.json --output /tmp/covered-design.json`

기존 A/B/C 후보 포트폴리오의 두 가지 조건을 모두 통과해야만 패키지를 만든다.

1. 선언한 모든 정책의 타이밍 목표를 충족한다.
2. **새로운 마일스톤·레이어·자동화·환생** 각각이 적어도 한 정책의 시뮬레이션에서 실제 달성·해금·자동 행동 실행·환생 완료되었음을 확인한다. 자동화 구매/해금만 했고 한 번도 작동하지 않았다면 통과하지 못한다.

통과 후보가 없으면 `package:null`. 통과하면 기존 `synthetic_growth_structure_design_v1` 포맷의 동일한 미승인 설계안 패키지를 제공하며, 후속 `balance.structural_design_package_audit`에서 재실행 가능하다.

**주의:** 합성 런타임 내 활동 증거만 의미한다. 기존 콘텐츠 변경이나 경제 재화·액션 신규 추가의 가치 분석은 범위 밖이다. 원본 6게임의 현실 활성 시간, 진짜 플레이어 편의, 경제적 최적성, 승인 여부를 도출하지 않는다. `user_approved=false`, `automatically_applied=false`를 유지한다.

테스트: `python -m unittest discover -s tests -p 'test_content_covered_design_export.py' -v`.
