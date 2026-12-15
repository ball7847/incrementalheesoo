# 목표시간 진단과 설계 후보 설명

`python -m balance.structural_design_explain balance/examples/structural-design-explain.json --output /tmp/explain.json`

기존 finite A/B/C 포트폴리오 결과로부터 후보별·정책별 목표를 `in_window`, `too_early`, `too_late`, `right_censored`, `content_absent`, `run_ineligible`로 정확히 구분한다. 목표 초와 관측 초의 부호 있는 차이, 관측된 자동화 발동·획득 레벨, 수동 시도, 종단 재화를 표기한다. 사용자가 요구한 시각보다 너무 빠른 성장도 실패다.

요소 제거(단일 ablation) 결과는 `no_observed_effect_within_scope` 또는 `observed_counterfactual_difference`처럼 관측 범위를 한정한다. 미관측 또는 실행 불가에서 죽은 콘텐츠 판정 불가. 실제 사용자 클릭 초 절약, 전역 최적성, 원본 게임 동등성 판단 불가. 실행 예시는 합성 4레이어 28가상일이며 현실 Shark 28일 기록과 무관하다.

검증 `python -m unittest discover -s tests -p 'test_structural_design_explain.py' -v`.
