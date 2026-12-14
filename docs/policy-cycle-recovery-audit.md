# 정책별 환생 주기 및 생산 회복 분석 (신규 경제 설계 도구)

**대상:** 사용자가 작성한 `balance` JSON 경제. 이 분석은 기존 외부 게임 6종의 원본 런타임이 아니라 **자체 고정 틱 시뮬레이터**의 출력이며, 게임 밸런스 자동 승인이나 인간 플레이 평균 시간을 의미하지 않는다.

## 실행

저장소 루트에서 아래 명령을 실행한다.

```sh
python -m balance policy-portfolio balance/examples/reset-recovery-economy.json balance/examples/reset-recovery-policies.json
python -m balance policy-portfolio balance/examples/reset-recovery-economy.json balance/examples/reset-recovery-policies.json --output /tmp/policy-portfolio.json
python -m unittest discover -s tests -p 'test_balance_policy_portfolio.py' -v
```

첫 파일은 동일한 출발 경제·시뮬레이션 기간·틱·생산 규칙을 담는다. 두 번째 파일은 2~6개 행동 정책, 1~12개 목표 이벤트, 선택적인 환생 후 생산 회복 기준을 정의한다. 각 정책의 명시한 필드는 기본 경제 정책을 덮어쓰며, 기존 경제 JSON은 수정하지 않는다.

```json
{
  "policies": [
    {"name": "immediate-reinvest", "mode": "priority", "priority": ["ascend", "generator"]},
    {"name": "manual-every-2s", "mode": "manual", "manual_interval": "2", "priority": ["ascend", "generator"]},
    {"name": "idle", "mode": "idle", "priority": []}
  ],
  "goals": {
    "purchase:generator#1": "2",
    "prestige:ascend#1": "4",
    "prestige:ascend#2": "8"
  },
  "recovery": {"prestige": "ascend", "currency": "coins", "occurrence": 1}
}
```

## 회복 시간의 정확한 정의

1. 지정한 `prestige`의 N번째 **실제 리셋 이벤트** 시각 `t_reset`을 찾는다.
2. 그보다 **엄격하게 이른 마지막 틱 샘플**을 선택하고, 지정 재화의 생산 속도 `r_reference`를 기록한다.
3. 리셋이 수행된 시각을 포함해 이후 틱 샘플에서 `r >= r_reference`가 처음 성립한 시각을 `t_recovery`로 기록한다.
4. 결과 `seconds_after_reset = t_recovery - t_reset` (게임 시뮬레이션 초). 목표 시각 내 복구하지 못한 경우 **null**, 실제 리셋 자체가 없으면 `reset_not_observed`, 리셋 전에 측정할 샘플이 없으면 `no_pre_reset_sample`로 구분한다.

이 수치는 **환생 직전 정확한 순간의 생산속도**가 아니라 *직전 틱의 샘플 기준*이다. 같은 시간에 여러 거래가 일어났거나 환생 직전 생산 계수가 바뀌었다면 실제 순간 기준 회복과 다를 수 있다. 또한 `>=`를 사용하므로 리셋 직후 생산이 감소하지 않았다면 회복 시간은 0초로 기록될 수 있다.

## 정책 비교 지표

- `goal_times`: 정책마다 실제 최초/N번째 구매·환생·마일스톤 도달 시간. 미관측이면 `null`.
- `goal_delta_vs_baseline_seconds`: 첫 번째 등록 정책을 기준으로 `정책 시간 - 기준 정책 시간`. 한쪽 미도달이면 `null`.
- `meets_all_deadlines`: 모든 목표가 관측되고 사용자 지정 시간 이내에 발생했는가.
- `transaction_counts`: 각 구매·환생 이벤트 수.
- `prestige_cycle_intervals_seconds`: 같은 Prestige에서 실제 연속한 N번째·N+1번째 리셋 사이 시간(`t[N+1] - t[N]`). 최초 환생까지의 전체 게임시간과 구분한다.
- `final_balances`, `final_rates`: **같은 시뮬레이션 종료 시각**의 재화 잔고와 생산속도. 구매비를 고려한 순자산이나 향후 수익률의 대용이 아님.
- `rate_recovery`: 앞에서 정의한 환생 직후 생산속도 회복 시간.
- `diagnostics`: 하드캡·미도달·같은 틱 거래 순환 등 기존 엔진 진단.

정책 수 6개, 전체 틱 샘플 예산 120,000으로 제한한다. 정책 우위나 회복 시간을 게임 간 재화 단위로 직접 비교하지 않는다. 새로운 `original_runtime_verified`, `automatic_balance_ready`, `global_policy_optimality_proven`는 모두 거짓이다.

## 검증 중 필요한 주의

- 첫 환생 뒤 두 번째 환생 시간은 `prestige:<id>#2 - prestige:<id>#1`로 별도 계산해야 한다. 전체 게임 시작부터 두 번째 환생까지의 시간과 같은 수치가 아니다.
- 테스트 예제는 초당 기본 생산 1코인, 발전기 구매 1코인·생산 증가 3코인/s, 첫 리셋 요구 7코인이다. 이 경제는 기능 검사용으로 자체 작성한 것이며 실제 마이닝된 게임의 수치가 아니다.
- 비교 중 성능 차이가 발생하면 `--output`을 사용해 정책별 원인 이벤트·진단을 보존하고 기준선 정책의 우선순위·수동 입력 간격을 확인한다.
- 후속 작업은 이 도구에서 비용 및 생산 매개변수 `design-grid` 후보와 여러 정책을 교차 평가하는 설계 요구 검증, 그리고 정밀도·틱/시간 민감도와 원본 외부 게임의 별도 인증으로 이어진다.
