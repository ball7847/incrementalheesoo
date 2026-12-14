# TPT 첫 P → p11 → 두 번째 P: 범용 엔진의 한정 대응 실험

## 추가 검증 — 기존 실제 원본/부분 VM 경계

[TPT 50ms UI·부분 VM·Decimal 동결자료 삼자 비교](../reports/tpt-ui-vm-50ms-clock-gap-20261214.md)에 따르면 기존 공식 원본의 **부분 VM/Decimal 50ms 임계값은 10.00초**인 반면 **실제 Vue UI 리셋은 10.05초**다. 소수점 누적 오차만으로 이 50ms 차이를 단정할 수 없다. 경계 시각 UI 업데이트·캐시·리셋 허용 상태의 독립 원본 체크포인트를 추가 확보해야 한다.


**이 모델은 원본 TPT를 복제하지 않는다.** 이미 검증된 공식 원본 UI 이벤트에 맞춰 50ms 고정 틱으로 작성한 최소 설계 경제이며, 원본과 비교해 남는 **한 틱(0.05게임초) 불일치**를 드러내는 의도적인 음성 검증 사례다.

## 발견된 기존 경제 모델의 표현 한계

TPT 1.3.1 실제 새 게임은 Points **10**에서 시작하고, 첫 P Prestige 후 Points는 **0**이 된다. 이전 `balance` 스키마는 단일 `currencies.points.initial`을 **게임 시작·환생 후 복구의 양쪽에 사용**했다. 이로 인해 원본 초기 Points10과 환생 후 Points0을 한 모델에 동시에 기술할 수 없었다.

이번 개정은 `currencies.<id>.reset_to`를 선택적으로 추가한다.

```json
"points": {"initial": "10", "reset_to": "0", "rate": "0"}
```

- `initial`: 최초 새 게임 시작 잔고.
- `reset_to`: 해당 재화를 리셋하는 환생 수행 시 복구할 잔고.
- `reset_to`를 생략하면 이전과 동일하게 `initial`로 복구한다.
- 하드캡을 정의했다면 시작·리셋 잔고 모두 상한 이하여야 한다.
- 환생 직후 다시 즉시 환생할 수 없다는 기존 검증은 `reset_to`를 지정한 경우 복구 잔고에 대해 판정한다.

## 동일 관측 자료에 대한 시간 대조

```sh
python growth-models/tpt_to_balance_observations.py --policy buy-now --output /tmp/tpt-now-observed.json
python -m balance compare-observations balance/examples/tpt-p11-surrogate-buy-now.json /tmp/tpt-now-observed.json --verify-evidence-root .

python growth-models/tpt_to_balance_observations.py --policy buy-at2 --output /tmp/tpt-later-observed.json
python -m balance compare-observations balance/examples/tpt-p11-surrogate-buy-at2.json /tmp/tpt-later-observed.json --verify-evidence-root .

python growth-models/tpt_to_balance_observations.py --policy no-p11 --output /tmp/tpt-none-observed.json
python -m balance compare-observations balance/examples/tpt-p11-surrogate-no-p11.json /tmp/tpt-none-observed.json --verify-evidence-root .
```

| 정책 | 사건 | 공식 고정 원본 UI | 단순 설계 엔진 | 모델−원본 |
|---|---|---:|---:|---:|
| buy-now | 첫 P | 0 | 0 | 0 |
| buy-now | p11 구매 | 0 | 0 | 0 |
| buy-now | 두 번째 P | 10.05 | 10.00 | −0.05 |
| buy-at2 | 첫 P | 0 | 0 | 0 |
| buy-at2 | p11 구매 | 2.00 | 2.00 | 0 |
| buy-at2 | 두 번째 P | 12.05 | 12.00 | −0.05 |
| no-p11 | 두 번째 P | 25초까지 미관측 | 25초까지 미관측 | 사건 시각 검증 불가 |

동일한 비교에서 `cycle:p#1`도 두 구매 정책 모두 모델이 원본보다 0.05초 이르게 계산된다. 이는 원본 두 번째 환생의 **가능 시각**이 아닌 **실제 UI 리셋 시각** 기준 결과다.

두 모형 모두 출처로부터 단순화된 경제다. 즉 0.05초 차이의 정확한 **원인**은 이 실험만으로 특정할 수 없다. 원본 50ms 루프의 계산/표시 갱신 순서, UI 입력 처리 및 원본 상태 체크포인트를 추가로 검증해야 한다.

## 범위 제한

- 원본 TPT 1.3.1, 공식 고정 GitHub 소스, 첫 P/p11/두 번째 P만 대상.
- 원본 UI와 자체 경제 엔진의 구간 단순 모델은 독립 참조가 아니다. **신규 E4/M3 적격 인증이나 전체 게임 원본 동등성 증가 0**.
- 세 가지 정책의 구매 행동을 각각 명시했지만 다른 플레이 정책 또는 원본 상태 전이의 모든 재화를 재현한 것은 아니다.
- no-p11은 25게임초 이후 언제/가능한지 확인할 수 없다.
- 본 원본에서 검증된 새 사용자 게임 밸런싱 수치를 산출하는 단계가 아니라, 기능/모형 격차를 확정하는 검증 단계다.
- `automatic_balance_ready=false`; `compare-observations`도 항상 `original_runtime_verified=false`를 유지한다.

테스트:

```sh
python -m unittest discover -s tests -p 'test_balance_tpt_surrogate.py' -v
python -m unittest discover -s tests -v
```

다음 작업은 실제 `js/game.js`, `getPointGen`, Vue 버퍼/업그레이드 참조를 확인하고 0.05초 지연의 조건을 독립 원본 참조로 증명한 후, 해당 원본 구간에 **정확히 제한된 효과 순서 모델**을 추가하는 것이다. 검증 전 임의의 0.05초 보정값을 넣어 오차를 0으로 만들지 않는다.
