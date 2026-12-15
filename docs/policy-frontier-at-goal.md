# 신규 게임 성장구조 설계 — 목표 도달시간과 이벤트 시점의 미사용 재화

## 실행

```sh
python -m balance policy-frontier \
  balance/examples/goal-event-frontier-economy.json \
  balance/examples/goal-event-frontier-policies.json \
  --goal reach_five --currency shards \
  --output /tmp/policy-frontier.json
```

입력은 **사용자가 직접 설계한 경제 모델**과 서로 다른 2~6개 정책 및 1~12개 사건 목표의 JSON이다. 이 예제는 합성 검증 게임이며 Shark 원본 수치를 재사용한 게임이 아니다.

## 측정하는 값

- 목표 도달시간: 지정한 milestone 또는 `prestige:ID#N`, `purchase:ID#N` 사건의 관측 게임초. 목표가 관측되지 않으면 `null` / 관측 종료로 처리한다.
- **목표 이벤트의 재화 잔액**: 목표가 발생한 그 틱의 **구매·환생 처리가 끝난 뒤, 다음 생산 적립 이전의 잔액**이다. 전체 시뮬레이션 종료 시 잔액을 혼합하지 않는다.
- 목적 함수는 `goal_time_game_seconds` 최소화 및 `currency_balance_at_goal` 최대화의 2개로 고정한다. 둘을 합산한 임의 점수나 재화-시간 환율을 만들어내지 않는다.
- 다른 정책과 비교해 목표시간이 같거나 빠르고, 목표 시점 잔액이 같거나 많으며 적어도 한쪽이 엄격하게 우월할 때만 지배로 분류한다. 두 값이 완전히 같으면 둘 다 비지배로 남는다.
- 목표를 관측하지 못한 정책은 **미도달/우측 검열**로 별도 보고하고, 도달시간을 무한대 또는 임의 대체값으로 채우지 않는다.

## 내장 합성 예제에서의 예상 결과

| 정책 | 목표 사건 `reach_five` 관측시각 | 당시 미사용 shards | 판정 |
|---|---:|---:|---|
| `invest-at-zero` | 2 게임초 | 0 | 비지배 |
| `save-currency` | 5 게임초 | 1 | 비지배 |
| `invest-at-three` | 4 게임초 | 0 | 첫 투자에 지배됨 |

목표는 Coins 5 이상이며, 투자 정책은 초기 Shard 1개를 사용해 Coins/s를 1에서 4로 높인다. 첫 투자 경로는 2게임초에 Coins 8로 목표에 도달하고, 저축 경로는 5게임초에 Coins 5로 도달한다. 늦은 투자 경로는 목표 도달 시점이 느리고 재화 잔액도 더 좋지 않다.

`policy-portfolio`의 기존 최종 재화 및 생산량 결과는 유지하되, `goal_event_balances`와 `goal_event_rates`를 추가해 **실제 목표 발생 시점의 수치**를 보존한다.

## 증거 범위

이는 신규 경제의 **유한 정책 집합**에 대해 결정론적 시뮬레이터가 계산한 도달시간·재화 Pareto 비교다. 공식 원본 게임의 도달시간 검증과 구분한다. 원본 6종의 전체 인증, 전 정책 전역최적화, 자동 밸런싱 적격 판정을 뜻하지 않으며 결과는 `original_runtime_verified=false`, `automatic_balance_ready=false`다. 원본 자료로 수치를 검증하려면 별도의 `compare-observations`/ `compare-curve` 증거 계약이 필요하다.
