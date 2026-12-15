# 원본 성장곡선 기준값 검증을 통과한 수치 제안 (2026-12-15)

실제 증분형 게임의 코드를 기준으로 밸런싱을 수행하려면, 소스 수치를 찾는 것뿐 아니라 **현재 모델이 실제 게임과 같은 시점에 같은 재화·생산율을 출력하는지** 확인해야 한다. 이 기능은 기존 수치 제안 앞에 반드시 데이터 일치 검사를 붙인다.

## 실행

```sh
python -m balance propose-calibrated \
 balance/examples/source-backed-calibrated-economy.json \
 balance/examples/integrated-five-cycle-design.json \
 balance/examples/source-backed-toy-manifest.json \
 balance/examples/source-backed-calibration-checkpoints.json \
 --source-root . --verify-half-step \
 --best-config /tmp/qualified-economy.json \
 --output /tmp/calibrated-proposal.json
```

이 예제의 경제·코드·체크포인트는 모두 **인위적 합성 자료**다. 독립 원본 런타임 검증 결과가 아니다.

## 엄격한 진행 순서

1. SHA-256으로 고정된 실제 소스 파일에서 지원되는 숫자 상수를 읽는다.
2. 상수값과 현재 경제 모델의 해당 값이 정확히 같은지 확인한다.
3. 비교 자료의 시작 상태 ID·정책 ID·게임초 단위가 모델의 `comparison_contract`와 완전히 일치해야 한다.
4. 선언된 `post_actions_pre_production` 체크포인트마다 **재화 잔액 및 초당 생산율**을 다시 계산하고 절대 오차와 허용치를 비교한다.
5. **한 항목이라도 불일치하면** `blocked_baseline_curve_mismatch`로 수치 제안을 수행하지 않고, 오차와 해당 시점을 보고한다.
6. 비교 지표가 모두 일치하면 기존 `propose-from-source`를 사용해 목표 성장시간 역산, 최소 변경 후보 선별 및 3~5회 환생 결과를 계산한다.
7. 목표조건에 적합한 수치 후보가 없으면 제안 경제 JSON을 생성하지 않는다.

외부 원본 관측으로 선언한 파일은 `--evidence-root`가 반드시 있어야 하며, 실제 파일 바이트 SHA-256을 확인한다. 이는 **파일이 바뀌지 않았다는 뜻이지 해당 관측이 정말 원본 게임에서 나왔는지는 별도 증명이 필요하다.** 합성 자료는 `synthetic_fixture`로 표시하며 외부 원본 인증으로 바뀌지 않는다.

## 해석 제한

- 검증할 수 있는 것은 **명시한 정책·시점·재화와 생산율**뿐이다. 명시되지 않은 행동 정책, 환생 규칙, 오프라인 진행, 다른 소프트캡 및 후반부 구간까지 자동 일치를 주장하지 않는다.
- 현재 범용 경제 엔진을 별도 정의해야 한다. 임의 JS/TS 게임 파일을 받아 완전한 모델을 만들거나 모든 공식의 동등성을 자동 입증하는 기능은 아니다.
- 따라서 성공 보고서에도 `source_observation_origin_independently_proven=false`, `original_runtime_verified=false`, `automatic_balance_ready=false`가 유지된다.
- 실제 게임을 밸런싱할 때는 원본 코드에서 독립 추출한 구매/환생 이벤트와 여러 정책의 런타임 체크포인트를 추가로 검증하는 것이 필요하다.

이 검사를 통과한 결과는 단순한 수치 추정에서 한 단계 나아간 **선언된 관측치에 대한 조건부 모델 검증**이지만, 완성된 게임 원본 등가성 증명은 아니다.
