# P6/P7: 새 레이어 비용과 마일스톤 생산 효과 공동 설계 실험

balance.two_dimensional_structure_design.search_layer_milestone_pareto는 사용자 제공 유한 후보에서 유료 레이어 비용과 마일스톤 생산 배율의 **2차원 조합**을 고정틱으로 시험한다. P3 장기 전게임 인증이 아니라 P2 구조 엔진의 합성 밸런싱 실험이다.

- 입력 두 축: layer_cost_candidates × milestone_multiplier_candidates (최대 100개 조합).
- 입력 목표: 1~6개 사건의 (type,id,target,tolerance). layer_purchase, layer_unlock, automation_activation, automatic_action, milestone, scheduled_reset 등 지원.
- 각 후보를 원본 구조경제 스냅샷에서 별도로 시작하여 사건별 최초 시각을 기록한다. 목표 사건 미도달은 null/right_censored=true로 유지한다.
- 모든 목표시간 범위를 만족한 후보에서 시간 오차 합계를 최소화하고 종단 재화 보유량을 최대화하는 **제한적인 Pareto 집합**을 계산한다.
- 같은 두 목표에 부합하더라도 종단 잔액이 낮은 조합은 지배당할 수 있다. 최종 추천값은 오차합→종단재화→후보 수치 순의 결정적 우선순위를 사용한다.
- 현재 가격+효과 두 축만 조정하며 재투자·환생·오프라인·사람 조작시간과 전체 게임 중반/엔딩까지의 동적 최적성은 검증되지 않았다. 검증 불가 결과를 임의로 보충하지 않는다.
- 원본 가격을 새 값으로 덮어쓰지 않으며, 사용자의 승인 없이는 새 성장 구조를 실제 게임에 반영하지 않는다.

예시: ore 초당1, ore2에서 마일스톤 달성, 생산율 2배/3배 후보; 레이어 비용4/8; 자동화 구매 비용2·주기2s; 목표 유료 레이어 구매3s·첫 자동 구매 실행6s. 비용4와 배율2/3은 두 시간 목표를 만족하지만, 배율3은 종료 재화가 더 많아 현재 조건의 Pareto 대표안이다.

안전성: 모든 후보와 실측 게임틱 총 예산 최대 300,000; 지평 100,000틱 이상 단일 후보는 기존 고정틱 budget 거부. 실사용 추천 적격/원본 패리티 false. 테스트: python -m unittest tests.test_two_dimensional_structure_design -v.
