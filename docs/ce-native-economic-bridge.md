# Calculator Evolution 1.1.37 — 원본 마이닝 187항목 범용 엔진 적용 감사

## 왜 이 작업을 하는가?

사용자가 제공한 실제 게임 6개를 마이닝했는데도 합성 경제 100개만으로 "범용"이라 결론 내리면 안 된다. 이번 작업은 **Calculator Evolution의 기존 원본 검증 기록 187개를 직접 검사해 각 항목의 실행 가능성 및 미지원 범위를 명시**하고, 원본 33ms 틱·5개 UI/VM 구매 정책에서 **실제로 동등하게 재현할 수 있는 부분 경제 구간만** 공통 Decimal 시뮬레이터로 계산한다.

실제 원본 게임 구매 공식을 새로 구현하지 않았는데도 모델이 구매시간을 맞췄다고 주장하는 것은 금지한다.

## 실행

```sh
python -m balance audit-native-ce --output /tmp/ce-original-economy-bridge.json
python -m unittest discover -s tests -p 'test_ce_original_bridge.py' -v
```

사용 원본 검증 자료:

- `games/ce/records.json`: Calculator Evolution 1.1.37 기반 경제·진행 요소 187개. 종류·고유 ID·데이터·원본 소스 코드 참조/해시를 확인한다.
- `games/ce/cpu-base-purchase-order-samples.json`: 원본 `calcAll`/`shopBuy`/Memory·Mine 정책을 시험한 초기 240게임초의 5개 정책·33ms 체크포인트. 코드가 원본 배포 스크립트를 호출한 선행 관측 증거다.
- `growth-models/ce_original_shop_policy_analysis.py`: 원본 브라우저 5정책의 고정 요약과 부분 소스 VM의 이벤트/잔액을 비교하며 공식 커밋 `5915cc2917923b8c7c5e646c5304a7ae9db3379f`를 검사한다.

## 이번에 구현된 구체적 범위

1. 총 187개 마이닝 요소의 종류별 집계를 계산하고, 모두 `source_inventory_element_coverage` 목록에 저장한다. 각 항목마다 원본 근거 위치와 **`not_converted_to_executable_original_rule` 상태**를 표시한다. 아직 원본 규칙 전체를 공통 모델로 이전한 항목이 없다는 점을 숨기지 않는다.
2. 원본 5정책 `cpu-first`, `base-first`, `cpu-only`, `base-only`, `no-buy`의 CPU/Base 구매 기록·구매시간·최종 Money 잔액과 생산율을 원본 자료에서 파싱한다. 구매시간을 공통 모델이 역산했다고 주장하지 않는다.
3. 구매가 끝난 **145.002초 이후의 Money 생산 구간** 중 원본상 Mine 프로그램이 유지되고, CPU/Base 레벨·Money 생산율이 같고, 중간에 구매가 없던 연속 체크포인트 구간을 찾는다.
4. 각 구간의 원본 시작 Money 잔액·초당 Money 생산율·정확한 게임초 길이와 `step=0.033`을 **범용 경제 모델 JSON**으로 변환한다. 원본의 33ms 프로그램/구매 판단은 이 짧은 **고정 생산 구간**에선 필요하지 않다.
5. 기존 범용 `configured_run`을 실제 실행해 마지막 Money 잔액과 생산율을 원본 다음 체크포인트와 정확히 비교한다. 한 구간이라도 틀리면 `scoped_original_money_interval_mismatch`; 실제 원본 기록을 수정하거나 오차 보정을 강제로 넣지 않는다.
6. 새 보고서는 5정책별 **재현 구간 수·정확히 일치한 구간 수·각 구간의 전후값과 오차**를 출력한다.

원본 CE는 초기 CPU 구매 뒤 Money 생산율이 `0.0021/s → 0.0042/s`로 변하는 것이 기존 자료에서 관측된다. 실제 CPU 구매 시각은 정책마다 다르다. 이 CPU 가격/구매 시각을 범용 모델이 도출했다고 주장하지 않는다.

## 명시적 미지원 — 다음 개발

- **CPU, Base 실제 구매가격·다중 레벨 bulk**: `calcShopCost` 원본 함수, 업적별 할인과 Quantum 42 구매 비용 처리의 정확한 순서가 범용 비용식과 다르다.
- **프로그램 전환**: Increment/Memory/Mine 실행이 상호배타적이고 Number/Digit/CPU 사용량과 연결되어 있다. 원본 전체 초기 정책을 현 범용 고정 생산율 모델로 전환하면 안 된다.
- **연구·자동화·도전·격자·환생**: 수십 가지 조건·중첩 효과와 리셋 보존 여부가 현재 공통 모델에 모두 구현된 것은 아니다.
- **임의 원본 경제 신규 업그레이드 자동 추천**: 이번 범위는 실제 원본 33ms Money 구간과 공통 생산 계산의 파편적 동등성 확인에만 해당한다. 원본의 모든 경제 요소를 재현한 후에야 엄격한 추천 자격을 검증해야 한다.

보고서의 `full_original_game_covered`, `original_cpu_base_purchase_mechanics_reproduced_by_generic_engine`, `automatic_balance_ready`는 모두 `false`. 개별 브라우저 JSON 파일의 바이트 원본을 이 명령에서 재검증하지는 않으므로 `source_original_browser_json_bytes_independently_verified=false`이며, 고정 저장소의 원본 UI 대조와 독립 실행 증거를 혼동하지 않는다.

**2026-12-15 후속 우선순위 변경:** CE 원본 전체 5정책의 모든 구매 시각을 맞추는 것이 다음 필수 단계는 아니다. CPU/Base 가격·프로그램 전환 공식과 자동화·레이어·리셋·마일스톤의 실제 동작을 마이닝하고 **대표 구매/해금/전환 사건**만 검증한다. 게임 전체의 긴 성장구간을 빠르게 분석하는 공통 상태/이벤트 엔진을 개발하며, 미지원 원본 규칙은 차단한다. [새 최종 목표·원칙](whole-game-growth-design-objectives.md) 및 [개발 우선순위](../ROADMAP.md)를 따른다.
