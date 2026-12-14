# 원본 TPT 50ms 선생산 캐시 판정 방식: 신규 경제 엔진 제한 옵션

## 확인된 원본 메커니즘

고정 원본 [경계 실측 JSON](../games/tpt/tpt-original-ui-50ms-boundary-summary.json) 및 [전용 원본 CI](https://github.com/ball7847/incrementalheesoo/actions/runs/49219799373)에서 다음 상태를 실측했다.

- 첫 p11 즉시 구매: 10.00게임초에 Points=10.000000000000007, `tmp.p.baseAmount`=9.950000000000006, `canReset=false`/UI 잠김.
- 10.05초엔 Points=10.050000000000008, 캐시=10.000000000000007, `canReset=true`/UI 열림.
- p11 2초 후 구매에서도 12.00/12.05초에 동일한 캐시·버튼 전환을 관측했다.

공식 GitHub TPT 1.3.1 `js/game.js`는 50ms 콜백에서 `updateTemp();gameLoop(diff);fixNaNs()` 순서로 처리하고, `canReset(p)`는 `tmp.p.baseAmount`와 `tmp.p.requires`를 비교한다. 새 Points는 `gameLoop`에서 누적되지만 환생 판정의 캐시는 그 앞 `updateTemp`에서 만들어지므로, 임계값 경계에서 실제 잔액과 환생 가능 시각이 1틱 분리된다.

## 설계 엔진에서의 명시적 대응

기존 기본 방식 `current_balance`는 변하지 않는다. TPT의 이 소스 실행 순서를 **선택적으로** 재현할 때만 다음을 설정한다.

```json
"simulation": {
  "duration": "25",
  "step": "0.05",
  "prestige_gate_mode": "source_preproduction_cache",
  "policy": {"mode":"priority","priority":["p","p11"]}
}
```

이 설정은 **환생 자격 비교에만** 직전 생산 이전의 잔액 캐시를 사용한다. 실제 환생 수행 직후는 캐시를 현재 초기화 잔고로 무효화하여 같은 틱의 중복 환생을 막는다. 구매·보상·생산 계산의 다른 순서는 기존 엔진 규칙 그대로다.

## 2초 지연 구매 정책의 실제 행동 계약

원본 `buy-at2`는 **p11 구매만 2게임초까지 보류**하고, P 환생 가능 여부는 이후에도 매 50ms 틱마다 확인한다. 따라서 전체 행동을 `manual_interval=2`로 제한하면 같은 정책이 아니다.

이번에 `simulation.policy.action_earliest_at`을 선택적으로 추가했다.

```json
"policy": {
  "mode": "priority",
  "priority": ["p", "p11"],
  "max_per_step": 10,
  "action_earliest_at": {"p11": "2"}
}
```

구매 `p11`은 2초 이후에만 허용하되 `p` 리셋 판정은 매 틱 계속 실행한다. 등록된 구매 행동만 지연시킬 수 있고, 시뮬레이션 시작 이전·종료 이후 시각이나 미등록 ID는 거절한다. 기존에 설정이 없는 정책은 영향을 받지 않는다.

## 원본 이벤트 도달 시각 회귀

```sh
python growth-models/tpt_to_balance_observations.py --policy buy-now --output /tmp/tpt-buy-now.json
python -m balance compare-observations balance/examples/tpt-p11-source-cache-buy-now.json /tmp/tpt-buy-now.json --verify-evidence-root .

python growth-models/tpt_to_balance_observations.py --policy buy-at2 --output /tmp/tpt-buy-at2.json
python -m balance compare-observations balance/examples/tpt-p11-source-cache-buy-at2.json /tmp/tpt-buy-at2.json --verify-evidence-root .

python -m unittest discover -s tests -p 'test_balance_source_cache_gate.py' -v
```

| 정책 | 원본 UI 두 번째 P | 기존 현재 잔액 판정 | 캐시 사용 모델 | 캐시 모델 오차 |
|---|---:|---:|---:|---:|
| p11 즉시 구매 | 10.05 | 10.00 | 10.05 | 0 |
| p11 2초 후 | 12.05 | 12.00 | 12.05 | 0 |
| p11 미구매 | 25초까지 미관측 | 미관측 | 미관측 | 비교 불가 |

**이 대응은 TPT P/p11 초기 구간의 이벤트 시각 2개 정책에 한정된다.** 모델의 다른 재화·원본 저장/오프라인·효과 중첩·공식 전체 성장 등가성은 검증되지 않았다. 원본 참고자료를 사용해 구체적인 시뮬레이터 틱 판정 방식을 교정했다는 뜻이지 외부 게임 E4/M3 구간을 추가 인증한 것이 아니다. `compare-observations`의 `original_runtime_verified=false` 및 자동 밸런싱 적격0은 계속 유지한다.

숫자 0.05초를 수동 오프셋으로 더한 것이 아니라 **원본 캐시 갱신 순서를 모형화**했으며, 틱 크기가 달라지면 결과도 다시 검증해야 한다.
