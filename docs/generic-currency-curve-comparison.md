# 수치 성장 곡선 대조: 원본 관측 체크포인트와 모델의 재화/생산량 검증

## 목적

`compare-observations`는 이벤트가 **언제 발생했는지** 비교한다. 새 `compare-curve`는 동일한 조건의 재화 잔고 및 초당 생산량을 **여러 시각에서 직접 비교**한다. 도달 시간만 우연히 일치해도 중간 성장과 재투자 결과가 다른 게임을 동일 모델로 인증하지 않도록 설계했다.

```sh
python -m balance compare-curve balance/examples/tpt-p11-source-cache-buy-now.json balance/examples/curve-synthetic-checkpoints.json --require-within-tolerance
```

제공되는 JSON은 **독립적인 가상 회귀 데이터**다. 공식 TPT 원본 브라우저의 별도 [87 체크포인트 검증](../reports/tpt-original-point-curve-20261214.md)과 혼동하지 않는다.

## 입력 계약

대상 모델 JSON의 `comparison_contract`와 관측 JSON의 `scenario`에는 같은 `initial_state_id`, `policy_id`, `time_unit:game_seconds`가 모두 있어야 한다. 해당 계약은 **사용자 선언**일 뿐, 두 실제 실행 상태가 같은지는 외부 검증이 필요하다.

관측 JSON의 구조:

```json
{
  "scenario": {
    "initial_state_id": "scenario-1",
    "policy_id": "buy-policy-1",
    "time_unit": "game_seconds"
  },
  "source": {"kind":"synthetic_fixture","identifier":"test-trace"},
  "absolute_tolerances": {
    "balances": {"coins": "0.001"},
    "rates": {"coins": "0.0001"}
  },
  "checkpoints": [
    {
      "seconds": "1",
      "phase": "post_actions_pre_production",
      "balances": {"coins": "10"},
      "rates": {"coins": "2"}
    }
  ]
}
```

실제 외부 원본인 경우 `source.kind=external_original_runtime`, `source.identifier`, `source.path`, `source.declared_sha256`를 요구한다. `--verify-evidence-root ROOT` 옵션을 사용하면 지정된 루트 내부 파일의 실제 바이트 SHA-256을 대조한다. 해당 파일의 무결성이 확인돼도 원본 게임을 독립 실행했다는 **정당성 증명은 아니다**.

1~500개 체크포인트를 시간 오름차순으로 지정하고, 각 시점은 모델의 정확한 시뮬레이션 틱이어야 한다. `phase=post_actions_pre_production`은 **해당 시점까지의 구매·환생 처리가 끝났지만 다음 생산 적립 전**을 뜻한다. 각 재화/생산율에 허용 절대 오차를 지정하며, 차이는 `model-original`이다.

- `all_compared_fields_within_tolerance`는 제공한 수치 항목들에 **한해서만** 참이다.
- `max_absolute_errors_by_currency`로 재화별 최대 오차를 분리한다.
- `--require-within-tolerance`을 사용하면 허용 오차를 초과한 경우 종료 코드가 0이 아니어서 CI에서 실패로 검출할 수 있다.
- 관측되지 않은 환생/구매 사건은 이벤트 대조 도구의 `right_censored`를 사용한다. 이 수치 곡선 도구가 미측정 시각을 자동 보간하지 않는다.
- 시작값·정책·틱·오프라인 시간의 동일함을 **선언만으로 입증하지 않는다**. `original_runtime_verified=false`, `automatic_balance_ready=false`를 고정 유지한다.

## 다음 검증

TPT 초기 구간에서 얻은 87개 원본 Vue 체크포인트를 이 범용 계약으로 옮기고, Shark의 Fish/생산율처럼 **다른 원본 게임 재화의 동일 시각 대조**를 확대한다. 이후 지표별 정밀도 및 사건 순서 반례를 포함해야 새로운 설계 수치 승인에 활용할 수 있다.
