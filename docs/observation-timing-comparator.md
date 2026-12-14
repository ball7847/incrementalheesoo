# 성장 모델 대 원본 이벤트 관측: 조건부 시간 오차 비교 계약

이 명령은 **사용자가 제공한 관측 시간**과 **사용자 정의 경제의 시뮬레이션 목표 시간**을 대조한다. 원본 게임의 외부 코드 실행을 자동 수집하지 않으며, 관측 파일의 해시를 외부 원본 저장소와 자동 대조하지 않는다. 따라서 `original_runtime_verified=false`와 `external_source_sha_verified=false`를 유지한다.

## 사용

```sh
python -m balance compare-observations balance/examples/observation-contract-economy.json balance/examples/observation-contract-reference.json
python -m balance compare-observations balance/examples/observation-contract-economy.json balance/examples/observation-contract-reference.json --output /tmp/timing-comparison.json
python -m unittest discover -s tests -p 'test_balance_observations.py' -v
```

위 파일은 **검증용으로 직접 구성한 가상 데이터**다. 외부 게임의 실제 측정치가 아니다. 첫 이벤트 3초, 둘째 이벤트는 관측 주장 7초(허용 오차 1초), 실제 모델 6초, 장기 목표는 관측 종료 10초까지 미도달한 것으로 입력한다.

## 데이터 계약

경제 JSON에는 `comparison_contract`가 있어야 하고 참조 파일에는 동일한 `scenario`가 있어야 한다.

```json
{
  "initial_state_id": "fresh-start-v1",
  "policy_id": "idle-no-purchases",
  "time_unit": "game_seconds"
}
```

두 계약은 완전히 일치해야 한다. 이 계약은 **사용자가 선언한 비교 범위**이며, 실제 플레이 정책과 저장 데이터가 독립적으로 동일하다고 입증하는 서명은 아니다.

참조에는 `source.kind`가 `synthetic_fixture` 또는 `external_original_runtime`이어야 하고 `source.identifier`가 필요하다. 외부 원본이라고 선언하면 `source.path`, 64자리 `source.declared_sha256`를 요구하지만 **해시 자체의 진실성은 확인하지 않는다**. 해당 확인은 파일 내용을 확보하여 별도 SHA 재계산·원본 런타임 실행이 필요하다.

관측 행은 다음 둘 중 하나다.

- `{"label":"early","status":"observed","seconds":"3","tolerance_seconds":"0"}`: 해당 이벤트의 실제 도달 시간과 허용 오차. 모델 시간과 비교해 `model_minus_reference_seconds` 및 절대 오차를 계산한다.
- `{"label":"never","status":"right_censored","observed_until_seconds":"10"}`: 10초까지 **이벤트가 관측되지 않았음**만 의미한다. 모델도 미도달하거나 10초 이후라면 `censor_compatible_unverified`, 10초 이내 발생했다고 계산되면 `censor_conflict`다. 검열값을 이벤트의 실제 발생 시간으로 만들지 않는다.

1~24개 이벤트를 지정할 수 있다. 이벤트 이름은 기존 `prestige:xxx#N`, `purchase:xxx#N` 또는 등록된 마일스톤 ID를 사용한다. 목표 시간과 관측 종료는 모델의 동일 게임초 시뮬레이션 구간을 넘지 않아야 한다.

## 선택: 선언된 증거 파일의 실제 바이트 무결성 검사

`--verify-evidence-root`를 명시하면 참조 JSON에서 외부 원본으로 선언한 `source.path`의 바이트를 해당 디렉터리 안에서만 읽어 SHA-256을 계산하고 `declared_sha256`와 비교한다.

```sh
python -m balance compare-observations MY-MODEL.json MY-OBSERVATIONS.json --verify-evidence-root /path/to/evidence
```

SHA가 다르면 즉시 오류로 종료하며, 절대 경로·상위 디렉터리 이동(`..`)·증거 루트 밖 경로·10MB 초과 파일은 거절한다. 실제 바이트 대조가 완료되었을 때만 `external_source_sha_verified=true`를 반환한다. **단, 해시 무결성은 원본 게임을 독립 실행했다는 증거가 아니며** `original_runtime_verified=false`는 그대로 유지한다. 파일 자체가 실제 원본 게임의 실행 로그인지, 비교 시나리오가 동일했는지는 별도 인증 절차가 필요하다.

## 비교의 한계

- 시계 단위는 `game_seconds`만 받는다. 월드 시간, 실제 사용자 플레이 시간, 프레임/틱 단위는 변환 및 별도 일치 증명이 필요하다.
- 출력 JSON에는 경제 파일 내용의 SHA-256 지문과 비교 조건이 포함된다. 이 지문은 **모델 입력의 무결성 식별자**이며 외부 게임 원본 검증에 대한 인증이 아니다.
- `all_observed_rows_within_tolerance=true`는 **입력된 측정 행에 대한 허용 오차 충족**만 의미한다. 우측 검열과 빠진 구간이 존재하면 전체 재현을 뜻하지 않는다.
- 수치 오차는 틱 모델, 사용자 선언 정책, 관측 범위에 종속된다. 본 도구가 원본 게임의 자율 전투·오프라인·입력 지연·자동 구매를 자동으로 복제하지 않는다.
- E4/M3 공식 인증, 자동 밸런스 적격 판정 및 전체 게임 인증 수치는 증가하지 않는다.

향후 원본 대응 개발에서는 각 게임의 동결된 실제 실행 로그, 시작 저장 상태의 해시, 정책 스크립트의 코드 해시와 실제 게임 틱 단위 변환을 함께 보존한 다음 별도의 원본 인증 파이프라인으로 대조해야 한다.
