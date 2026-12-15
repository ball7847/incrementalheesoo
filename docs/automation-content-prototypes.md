# 신규 자동화 콘텐츠 후보 자동 조합

`python -m balance.automation_content_prototypes balance/examples/automation-content-prototypes.json --output /tmp/automation-prototypes.json`

사용자가 제공한 **구매 가격·해금 선행조건·기본 발동 간격·일괄 구매량**의 제한된 선택지에서 신규 자동화 객체를 실제 모델 스키마로 생성한다. 모든 가격과 간격 수치는 입력 선택지에만 존재한다. 해금 조건의 논리와 비용/획득 정책은 기존 범용 엔진의 인증된 합성 스키마로 검증한다. 기존 action ID를 정확하게 대상 지정하고 신규 automation ID 충돌이 없어야 한다. 최대 12개 후보를 만들어 동일 경제·정책의 목표시간 양방향 오차와 종단 재화 Pareto에 넘긴다.

이는 생성 결과를 사용자 게임에 적용하는 행위가 아니라 신규 콘텐츠의 **기획 제안**이다. 원본 게임에서 효율적인 자동화 가격·해금시각 또는 플레이어 클릭 시간을 추정하지 않는다. 가격/시간 선택지를 주지 않으면 임의 생성하지 않는다. 전역 최적해/원본 전체 패리티/사용자 승인 없음.

검증: `python -m unittest discover -s tests -p 'test_automation_content_prototypes.py' -v`.
