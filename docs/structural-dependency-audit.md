# 성장구조 선행조건 그래프 정적 감사

`python -m balance.structural_dependency_audit balance/examples/structural-dependency-audit.json`

합성 게임 경제/구조의 마일스톤·레이어·자동화·환생 선행조건을 **종류별 노드**로 연결해 강연결요소(SCC), 자기참조, 순환 선행조건, 그 조건을 요구하는 하위 콘텐츠를 찾는다. 예제에서는 `cycle_m`을 달성해야 `cycle_l`이 열리면서 `cycle_l`을 요구하는 `cycle_m`에 순환이 있다. 둘과 이를 필요로 하는 `blocked_auto`에 `potential_prerequisite_deadlock` 경고를 남긴다.

기본 상태에서 아직 달성한 milestone/layer/reset 기록이 없고 모든 선행조건이 AND인 **합성 런타임의 정적 의존성**에 관한 경고다. 자원 생산의 정적 공급원(initial/rate/action 생산/reset reward) 목록도 수집하지만, 소스가 있더라도 자금 부족·환생 정책·초과 비용 때문에 실제 도달 가능하다는 뜻은 아니다. 동적 시뮬레이션, 현실 사용자 시간 또는 원본 6게임의 실제 막힘을 증명하는 도구가 아니다.

테스트: `python -m unittest discover -s tests -p 'test_structural_dependency_audit.py' -v`.
