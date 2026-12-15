# 유한 구조 설계 후보 생성기

`python -m balance.structural_candidate_grid balance/examples/structural-candidate-grid.json --output /tmp/grid.json`

기존 A/B/C 포트폴리오 평가기에 여러 개의 명시적 구조 템플릿과 매개변수 축을 공급한다. 사용자가 정의한 생산기·자동화·레이어·마일스톤·환생 정의에 대해서만 비용·조건·효과·간격 등 기존 필드의 값을 카테시안 조합한다.

- portfolio에는 scenario/policies/goals/terminal_currency 등을 선언하되 candidates는 생략한다.
- bundles 각 항목: id, changes, axes. changes는 portfolio의 전체 객체 추가/교체와 동일. axis: id, change_index(0-based), path(정확한 기존 키 또는 배열 인덱스), values(명시적 후보값).
- 총 카테시안 후보 최대12. 여러 bundle의 합을 먼저 계산하여 예산 초과 시 부분 후보를 조용히 잘라내지 않고 거부한다.
- 같은 변경 내 겹치는 경로, 중복 축/대상/값, 미존재 경로, 런타임 미지원 규칙은 거부한다. 외부 함수나 임의 코드 실행 없음.
- 완전히 동일한 raw baseline 변경은 제거하고 완전 동일한 변경 묶음은 중복 기록으로 보고. A/B/C는 실제 남은 변경으로 분류한다.
- 정책별 목표, 반복 예약 환생 간격, baseline 및 개별 변경 제거 실험은 portfolio에서 검증한다. 목표 미달이나 미관측은 적격 추천하지 않는다.
- 결과에는 실제 선택 후보의 parameter assignments 및 실행 가능한 scenario 포함. 원본 전체 패리티/사용자 게임 규칙 승인/엄격 자동밸런스 자격은 부여하지 않는다.

단위 테스트는 6개 후보의 A/B/C 조합, 신규 milestone→paid layer→automation 4조합, 의존성 제거 오류, 배열 조건 경로, no-op/중복, 과도한 탐색, CLI를 다룬다. 정확한 실행 결과는 최신 PR CI 참조. 이후 조건 기반 자동 환생 정책을 portfolio에 연결하고 실제 원본 설계 패턴 기반 템플릿의 출처/검증 게이트를 추가해야 한다.
