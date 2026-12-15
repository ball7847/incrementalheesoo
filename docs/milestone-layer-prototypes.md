# 신규 마일스톤 + 레이어 공동 후보 생성

`python -m balance.milestone_layer_prototypes balance/examples/milestone-layer-prototypes.json --output /tmp/milestone-layer.json`

**마일스톤만 추가하거나 레이어만 추가하는 것이 아니라** 둘의 선행 의존성을 한 세트로 생성하고, 사용자 입력값에 포함된 목표게임초/허용오차·정책을 동일한 구조 엔진에서 평가한다. 마일스톤 발동 자원 임계값, 생산력 배율, 레이어 구매 가격의 조합(최대 12)을 전부 실제 candidate B로 생성한다. 같은 tick에서 마일스톤을 달성해 레이어 조건이 충족되면 레이어 구매까지 처리할 수 있다. 선택지는 입력된 원본 데이터가 아닌 가상 수치다.

단일 변경 제거 실험에서 마일스톤이 제거되면 레이어 조건 참조가 깨질 수 있다. 이 반례는 `invalid_counterfactual_dependency`로 보고하며 0효과/죽은 마일스톤이라고 판단하지 않는다. 이 도구는 최초 자동 환생·레벨별 보존을 새로 추정하거나 모든 원본 게임의 마일스톤 메커니즘을 보증하지 않는다.

검증 `python -m unittest discover -s tests -p 'test_milestone_layer_prototypes.py' -v`.
