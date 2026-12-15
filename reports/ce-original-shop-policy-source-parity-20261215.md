# Calculator Evolution — 원본 Chromium CPU/Base 5정책 정량 대조

## 원본 측정 범위

공식 Calculator Evolution v1.1.37, SHA `5915cc2917923b8c7c5e646c5304a7ae9db3379f`의 원본 파일 13개를 SHA-256으로 검증한 다음 5개의 독립 Chromium 새 시작에서 **실제 Program·Shop DOM 버튼**을 클릭했다. 최초 CPU/Base 구매 순서를 달리해 33ms 원본 게임 루프로 **239.976 가상 게임초**까지 실행했다.

[원본 브라우저 실행 CI #49429074752](https://github.com/ball7847/incrementalheesoo/actions/runs/49429074752) · [원본 5파일 메타데이터·SHA](../growth-models/ce-original-five-shop-policy-evidence-20261215.json) · [재계산 스크립트](../growth-models/ce_original_shop_policy_analysis.py)

| 정책 | CPU 최초 구매 (게임초) | Base 최초 구매 (게임초) | 239.976초 Money | Money/s |
|---|---:|---:|---:|---:|
| CPU 먼저 | 129.822 | 136.983 | 0.4326745 | 0.0042 |
| Base 먼저 | 144.111 | 134.574 | 0.4026676 | 0.0042 |
| CPU만 | 129.822 | 미구매 | 0.4626745 | 0.0042 |
| Base만 | 미구매 | 134.574 | 0.2213511 | 0.0021 |
| 아무것도 구매하지 않음 | 미구매 | 미구매 | 0.2513511 | 0.0021 |

총 **245개 체크포인트(정책당 49개)**를 수집했다. 원본 DOM 구매 시각·최종 Money·최종 Money/s는 이전 [부분 원본 VM 다섯 정책 데이터](../games/ce/cpu-base-purchase-order-samples.json)와 동일했다. 그 사실은 **이 다섯 프로그램 전환 및 상점 구매 경로**에 한정된다.

정책별 계산:

- CPU 우선 vs Base 우선, 최종 Money 차이 = `0.4326745 − 0.4026676 = 0.0300069`.
- CPU만 vs 무구매, 최종 Money 차이 = `0.4626745 − 0.2513511 = 0.2113234`.
- Base만 vs 무구매, 최종 Money 차이 = `0.2213511 − 0.2513511 = −0.0300000`.
- CPU만 vs 무구매, 최종 Money/s 배율 = `0.0042 ÷ 0.0021 = 2`.

이것은 **해당 239.976초 정책에서의 잔액·생산율 비교**이며 게임 전반의 최적 구매 전략은 입증하지 않는다.

## 원본 파일 무결성 및 재현

[전용 원본 아티팩트 재검증 CI](../.github/workflows/ce-five-shop-artifact-parity.yml)는 기존 공식 원본 실행의 결과 JSON 5개를 새로 다운로드해 파일 바이트 SHA-256을 비교한다. 원본 경로를 직접 실행하지 않고 수치만 베껴 쓴 JSON을 출처로 인정하지 않는다.

```sh
python growth-models/ce_original_shop_policy_analysis.py --check

python growth-models/ce_original_shop_policy_analysis.py \
  --source-dir DIRECTORY_WITH_FIVE_ORIGINAL_JSON_FILES \
  --check --output /tmp/ce-five-verified.json
```

원본 다섯 파일의 확인값은 [고정 SHA 레지스트리](../growth-models/ce-original-five-shop-policy-evidence-20261215.json)에 저장한다. 첫 번째 명령은 동결 메타데이터와 VM의 수치 비교이고, 두 번째 명령은 **실제 원본 JSON 5파일의 바이트 SHA 및 HTML Program·Shop 이벤트 확인**을 추가한다. `source_original_browser_json_bytes_verified`는 실제 검증을 성공한 경우에만 `true`다.

## 설계 근거와 한계

기본 생산량과 업그레이드 후 생산율이 같더라도 **투자 순서에 따라 남은 재화가 다르다.** 최초 구매 이후 현금 흐름이 다시 쌓이는 속도와 다음 업그레이드의 구매 시각을 함께 기록해야 한다는 설계 근거다. 단, 미검증 정책을 포함한 자동 추천·전역 최적해·인간 플레이 속도 또는 후반 Reboot/Quantum 경제에 대한 결론은 도출하지 않는다.

이 자료는 원본의 제한된 M2 경로 관측이고, 기존 범위 제한 E4/M3 2개 구간의 수를 늘리지 않는다. 원본 전체 게임 인증0·엄격 자동 밸런싱 적격0을 유지한다.
