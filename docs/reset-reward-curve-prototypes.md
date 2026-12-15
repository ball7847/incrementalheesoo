# 환생 보상 공식 후보 자동 비교

`python -m balance.reset_reward_curve_prototypes balance/examples/reset-reward-curve-prototypes.json --output /tmp/reward-curves.json`

기존 합성 환생 `rebirth`를 유지하면서 보상 곡선만 최대 12개의 **입력한 수치 조합**으로 변경한다. 초기 Ore 2/게임초, 5초·10초에 자동 환생. 다음 레이어 최초 5초 해금, Core8 마일스톤 최초10초 달성을 동시에 목표로 하고, 보상 기준량/정수 지수/최소 보상을 공동 후보로 평가한다. 미적격/미관측을 별도로 보고하며 테스트는 고정 틱과 하이브리드 같은 목표 관측을 요구한다.

기존 `reward_amount`는 후보에서만 `reward_formula`로 치환한다. 사용자 게임이나 원본 게임 코드를 변경하지 않는다. 원본 게임의 보상 공식/전체 28일 플레이 시간을 유추하지 않는다. 전역 최적 보장 없음.

검증: `python -m unittest discover -s tests -p 'test_reset_reward_curve_prototypes.py' -v`.
