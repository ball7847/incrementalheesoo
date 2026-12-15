# P7 기초: 신규 자동화의 구간별 제거 실험 (ablation)

`balance.automation_ablation.audit_automation_ablation(spec)`은 같은 가상 경제·시간 범위·고정 틱·구매 정책에서 모든 자동화가 있는 실행과 **자동화 한 개씩 제거한 실행**을 대조한다.

각 자동화의 해금/구매/활성/첫 실제 실행 시각, 실행 수, 제거 전후 최종 재화·행동 레벨 차이, 후보 사장/무효 가능성 메시지를 기록한다. 구매됐으나 실제 구매 행동을 일으키지 못한 경우 `purchased_but_no_action_within_horizon`, 아예 사지 못한 경우 `unbought_and_no_observed_impact`처럼 구분한다.

한 자동화 제거로 확보된 비용이 다른 구매를 앞당기는 상호작용도 함께 반영하므로, 동일하지 않은 종단 경제 결과의 차이를 보고하되 해당 자동화가 반드시 장기적으로 좋은지/나쁜지, 수동 조작을 몇 초 줄이는지, 전역 최적 정책인지 **추정하지 않는다**. 단일 구간·시험한 정책·지원된 고정틱 규칙 한정.

원본 CE의 Qubit capacity 방식 및 실제 Shark 자동화를 이 일반 비용 모델로 변환해 인증하는 기능이 아니다. 자동화·환생 복합·긴 기간 가속은 미지원. 테스트 `python -m unittest tests.test_automation_ablation -v`.
