# 100+ 요소 전체 경제 변경 영향 분석 — 첫 범용 확장 (2026-12-15)

## 목적

사용자 게임에 수십 개 생산기와 강화가 있을 때 일부 비용만 따로 계산하지 않고, **모든 행동을 동일한 Decimal 상태·재화·거래·생산·환생 엔진에 등록해 함께 시뮬레이션**한다. 여러 설계안의 목표 이벤트, 구매 이력, 전체 생산률, 잔액을 2~4개 행동 정책별로 비교한다.

이는 **대규모 경제 영향 분석의 기반**이지 수십 개 조정 변수를 자동 최적화하거나 게임 원본 런타임을 이미 재현하는 기능은 아니다.

## 재현 가능한 합성 실험

```sh
python -m balance.large_fixture --config /tmp/mass-economy.json --specification /tmp/mass-spec.json
python -m balance impact-audit /tmp/mass-economy.json /tmp/mass-spec.json \
  --max-actions 250 --max-total-ticks 240000 \
  --output /tmp/mass-impact.json
python -m unittest discover -s tests -p 'test_large_impact.py' -v
```

`large_fixture`는 기본값으로 **30개 생산기 + 50개 업그레이드 + 20개 특수 생산기 = 총 100개**를 생성한다. 3개 재화, 재화 간 구매 비용 및 생산, 4개 선행 마일스톤, 환생 1개를 등록한다. 40/60/20으로 조정하여 120개 사례도 테스트한다. 그 수치·구성은 **실제 마이닝한 어떤 게임도 아니며 성능과 회귀 테스트 전용 합성 자료**다.

## 입력

경제 형식은 기존 `balance.model` JSON 그대로다. 전체 게임 요소는 `actions`, `currencies`, `milestones`, `prestiges` 등 기존 스키마에서 등록한다. 변경 분석 사양 JSON은 다음 구조를 사용한다.

```json
{
  "goals": {"m40": "35", "m80": "80"},
  "comparison_currency": "coins",
  "checkpoints_seconds": ["0", "20", "50", "100"],
  "policies": [
    {"name": "producers-first", "mode": "priority", "priority": ["producer_00", "producer_01"]},
    {"name": "specials-first", "mode": "priority", "priority": ["special_00", "producer_00"]}
  ],
  "scenarios": [
    {"name": "base-rate-plus-one", "changes": {"/currencies/coins/rate": "3"}},
    {"name": "first-producer-plus-one", "changes": {"/actions/producer_00/production/coins": "2"}}
  ]
}
```

위 예제는 구조의 축약본이며 실제 생성 사양에는 전체 100개 행동 우선순위가 포함된다. 정책이 다른 경우 같은 경제에서도 행동 구매 순서와 시점이 달라질 수 있다.

## 출력 지표

- `baseline[policy]`: 모든 요소의 실제 구매 횟수, 첫/마지막 구매시각, 미구매 ID, 환생 이벤트 수, 목표별 도달시간 및 지정 시각의 재화·생산율.
- `scenarios[].parameter_changes`: 변경 전/후 값, 차이, 상대 변화율(기존 0이면 null).
- `scenarios[].policies[policy].goal_impact`: 목표별 이전·변경 후 도달시간, 시간 차이, 새 목표 대비 절대오차. 미도달이면 null.
- `checkpoint_impact`: 시간별 같은 재화의 잔고·초당 생산량의 이전/변경값과 차이.
- `action_purchase_impact`: 등록된 **모든 행동**에 대해 총 구매 횟수 및 첫 구매 시각 변경. 둘 중 한쪽만 구매했다면 첫 구매 시각 차이는 null.
- `modified_unbought_action_ids`: 해당 정책·관측 기간에 미구매한 요소. **쓸모없음·수치상 열세라는 판정은 아님.**

## 작업량 안전장치

- 행동: 기본 250개, 확장 제한 500개.
- 정책: 2~4개, 변경 시나리오: 1~6개, 시나리오당 변경 변수 최대 12개.
- 체크포인트: 1~24개(고정 시뮬레이션 틱 위치), 목표: 1~12개.
- 계획된 틱: 기본 240,000, 허용 상한 500,000.
- **행동 수 × 전체 계획 틱** 상한 8,000,000. 이는 실행시간 보장이나 확장성 성능 인증이 아니라 과도한 테스트를 막는 보수적 예산이다.
- 별도 원본 런타임 검증·멀티코어 탐색·고급 플레이 정책 추천은 하지 않는다.

## 현재 한계 / 다음 단계

이번 결과로 **100개 이상 요소를 서로 연결한 모델과 변경 영향 분석**을 실제 테스트할 수 있다. 하지만 현재 경제 엔진의 표현력(고정 가격 지수, 레벨당 가산 생산, 지정 생산 배율, 환생 보상 공식 등) 밖의 계산식, 효과 적용 순서, 실게임 코드 자동 추출은 여전히 미지원이다.

다음은 동일한 대규모 테스트 경제를 대상으로 `다수 변수 민감도 선별 → 유한 예산 적응형 탐색 → 다정책 목표 충족 → 영향 보고`를 결합해야 한다. 기존 `design-grid`의 2~3변수 전수 격자를 대규모 최적화라고 재포장하지 않는다.
