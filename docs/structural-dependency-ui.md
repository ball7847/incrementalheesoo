# 로컬 UI: 성장구조 순환 선행조건 검사

`python -m balance.structural_web_app --port 8766` 실행 후 '레이어 선행조건 순환·자원 공급원 검사'를 선택한다. 입력되는 합성 경제/구조에서 선행조건을 그래프로 파싱하여 순환 참조와 해당 순환에 의존하는 마일스톤·레이어·환생·자동화를 표시한다. 재화 공급원 목록에서 원천 생산 선언 여부를 보여 주지만 실제 생산 가동·해금 시점·해당 재화 충분 여부까지 확인한 결과는 아니다.

별도 CLI: `python -m balance.structural_dependency_audit balance/examples/structural-dependency-audit.json`

기존 실제 HTTP 예제 다운로드, 모든 모드 POST, JS node 구문 검사, 승인되지 않은 합성 규칙의 오용 방지를 유지한다. 경고와 원본 게임 증거 검증을 혼동하지 않는다.
