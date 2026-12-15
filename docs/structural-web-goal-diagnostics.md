# 로컬 전체 성장구조 UI: 진행 병목과 목표시간 실패 원인 연결

`python -m balance.structural_web_app --port 8766` 실행 후 두 신규 모드를 선택한다.

1. **레이어·환생·자동화 정체 진단:** 합성 단일 경제의 첫 해금 시각, 마일스톤 시각, 자동화 최초 실제 실행, 환생 횟수·반복 간격, 미관측/발동 실패를 종합. `python -m balance.structural_progression_diagnostics balance/examples/structural-progression-diagnostic.json`.
2. **목표시간 후보별 실패 원인:** 유한 기존 변경/신규 콘텐츠 후보의 각 정책 목표가 너무 빠른지/늦는지, 미관측인지/콘텐츠 부재인지 분리. `python -m balance.structural_design_explain balance/examples/structural-design-explain.json`.

HTML은 데이터를 textContent로 표시하고 결과 JSON 다운로드에서 모든 근거/경고를 보존한다. 원본 게임에서 실제 해금/병목이 일어났음을 인증하지 않으며, 28 가상일을 사용자의 현실 28일 경험으로 변환하지 않는다.
