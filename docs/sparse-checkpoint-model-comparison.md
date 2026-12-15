# 드문 체크포인트 관측 범위와 합성 성장 이벤트 직접 비교

`python -m balance.sparse_checkpoint_model_comparison balance/examples/sparse-checkpoint-model-comparison.json`

입력 **같은 합성 게임초 시계**의 snapshot-first-ever flags와 누적환생 횟수 관측 구간을 `balance.sparse_checkpoint_windows`로 계산하고, 시뮬레이션을 실제 재실행해 같은 레이어/마일스톤/환생 발생 횟수의 시각이 구간 내부인지 비교한다.

분류: `within_observed_interval`, `model_too_early_or_censor_conflict`, `model_too_late`, `model_event_unobserved_in_horizon`, `censor_compatible_unverified`, `uninformative_no_reference_observations`. 관측 구간에 들어왔다고 원본 수식/정확한 구매시각/플레이어 정책이 일치한다고 간주하지 않는다.

실제 사용자 현실 28일과 합성 28게임일을 자동으로 연결할 수 없으므로 **wall_elapsed_seconds**, calc ticks, AD source real-time ms는 거부한다. 실게임 체크포인트를 지원하려면 동일 저장 상태/정책/시간 변환을 독립적으로 검증한 뒤 별도 계약을 구현해야 한다. 본 예제는 source_kind=synthetic_fixture_only이며 원본 인증 0.

테스트 `python -m unittest discover -s tests -p 'test_sparse_checkpoint_model_comparison.py' -v`.
