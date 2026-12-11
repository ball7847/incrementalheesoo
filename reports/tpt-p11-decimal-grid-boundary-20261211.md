# Prestige Tree Rewritten: 0.1초 tick의 첫 p11 이후 Prestige 1틱 지연 원인 (2026-12-11)

## 기존 경계 현상

[원본 p11 구매/Point 생산/두 번째 Prestige 3-clock 자료](tpt-p11-clock-sensitivity-20261211.md)는 동일 정책에서 0.05초와 0.5초 틱은 두 번째 Prestige가 10초, 0.1초 틱은 **10.100000000000001초**에 발생했다. 본 실험은 이 차이를 [고정 원본 `break_eternity.js` Decimal 파일](https://github.com/Jacorb90/Prestige-Tree/tree/cec9198c8ce9a5c6d107179871cbe84fab92ae0d)의 반복 덧셈으로 직접 분리했다.

[실행 코드](../games/tpt/p11-decimal-grid-boundary-probe.cjs) · [원본 엔진 관측 JSON](../games/tpt/p11-decimal-grid-boundary-samples.json).

입력은 p11 기본 Point/s=1, Prestige 임계 Points10, 별도 구매 없이 `Decimal(0).add(Decimal(1).mul(dt))`를 반복한 것이다. 각 시간 격자에서 실제 게임과 동일한 원본 Decimal 연산 라이브러리를 사용한다.

## 수학적 10초와 실제 반복 수치값

| 틱 간격 | 10초까지 적립 횟수 | 10초에 실제 Decimal 잔액 | 처음 10 이상 |
|---:|---:|---:|---:|
| 0.05초 | 200 | **10.000000000000007** | 10.0초 |
| 0.1초 | 100 | **9.99999999999998** | **10.1초 (101틱)** |
| 0.5초 | 20 | **10** | 10.0초 |

0.1초에서는 차이 **약 1.954×10⁻¹⁴ Points**로, 엄격한 `>=10` 판정을 통과하지 못했다. 다음 0.1초 적립에서 10.09999999999998로 임계값을 넘어간다. 0.05초는 반대로 10초에 실제 잔액이 약 7.105×10⁻¹⁵ 높다. 이 현상은 "틱 간격만큼 정확하게 생산된다"는 수학적 기대와 반복 Decimal 누적의 부동소수점 구현 사이의 차이다.

**기존 원본 p11 5정책 중 즉시 구매 정책의 두 번째 Prestige 시각**과 새로운 격리 Decimal 테스트의 최초 `>=10` 시각이 세 격자에서 일치했다. 따라서 **동일 고정 실험에서 관측된 0.1초 지연은 반복 수치 적립의 경계 오차만으로 설명 가능**하다. 실제 브라우저 전체 루프의 타이머 설정·오프라인·업적 처리까지 원인을 입증했다는 의미는 아니다.

## 밸런싱 도구 적용

- "처음 임계값 10에 10초" 같은 목표를 설정할 때 실수/Decimal 반복 적립, `>=` 분기, 틱 격자 때문에 목표가 **1틱 늦을 수 있음**을 수치 예제로 확보했다.
- 임의 epsilon으로 구매 허용 조건을 바꾸거나 원본 실험 데이터를 반올림해서 일치시켜서는 안 된다. 원본과의 교차검증에서는 같은 Decimal 엔진/적립 순서/최초 임계 판정을 재현한다.
- 새 게임 자체에서는 사용자 승인하에 경제 규칙과 수치 정밀도/표시 반올림 정책을 별도로 설계할 수 있지만, 원본 기준을 추후 변경하지 않는다.

## 재현 범위

```sh
python tools/fetch_evidence.py tpt --directory ../work
node --expose-internals games/tpt/first-p11-clock-sensitivity-probe.cjs --check
node --expose-internals games/tpt/p11-decimal-grid-boundary-probe.cjs --check
```

첫 명령은 공식 원본 SHA-256 고정 자산 준비다. 최종 실험은 **원본 Decimal 엔진 격리 실행 E2/M1**이며 독립 브라우저·정상 성장 경로/M3 또는 자동 밸런스 적격 증거로 승격하지 않는다.
