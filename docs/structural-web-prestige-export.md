# 로컬 성장구조 UI의 환생 곡선 설계 및 확정 전 패키지 내보내기

`python -m balance.structural_web_app --port 8766` 실행 후 http://127.0.0.1:8766/ 접속.

두 모드 추가:
- **환생 보상 곡선 후보 탐색:** pre-reset source 재화, divisor/power/minimum의 명시된 후보만 비교. 레이어 해금/마일스톤 및 환생 목표시각을 동시에 평가한다.
- **적격 성장구조 설계안 JSON 패키지:** 후보 A/B/C의 정책별 목표 통과 후에만 가상 게임 경제 모델·콘텐츠 변경·관측 시각·승인상태(false)를 단일 JSON으로 출력한다. 미적격 후보의 package=null은 빈 설계안을 강제로 생성하지 않는 것이다.

UI와 HTTP는 새로운 게임 코드를 승인하거나 배포하지 않으며 목표 달성 28 가상 게임일도 사용자의 현실 28일과 혼동하지 않는다. `python -m unittest discover -s tests -p test_structural_web_app.py -v` 및 `tests/test_structural_http.py`에서 API 응답 검증.
