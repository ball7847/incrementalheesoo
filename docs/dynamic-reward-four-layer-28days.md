# 4레이어·동적 환생 보상·마일스톤: 28가상게임일 결합 경계

`python -m balance.structural_scenario_cli balance/examples/dynamic-reward-four-layer-28days.json --output /tmp/long-growth.json`

합성 Ore→Core→Essence→Star 4레이어, 매0.5게임일(43200초) Rebirth 56회, Core20마다 Ascend 11회, Essence4마다 Transcend 2회. Rebirth는 `floor((ore/43200)^2)` 보상으로 실제 보상 4 Core; 두 상위 환생은 명시적인 단위 보상. 3회 Rebirth 마일스톤 달성. 전체 기간 28일은 **가상 게임초의 실행 예산**이고 실제 Shark 첫 엔딩 현실28일의 캘리브레이션과 무관하다.

대표 목표 시각: 첫 Core 43200초, Essence 216000초, Star 864000초, Rebirth milestone 129600초, 마지막 56회 Rebirth 2419200초. 이벤트 기반 엔진의 허용 가속에서만 긴 기간을 실행한다. 전체 28일 fixed tick 대조는 수행하지 않으며 250초 축소 4레이어 모델에서 이벤트 순서·환생 수·최종 재화·체크포인트를 정확 비교한다. 자동화 해금·실제 오프라인/수동/AI 정책은 포함하지 않는다.

검증 `python -m unittest discover -s tests -p 'test_dynamic_reward_four_layer_long.py' -v` (실제 원본 인증 0, 자동 밸런스 적격 0 변동 없음).
