# 비선형 성장 구조: 고정 틱 폴백 (합성 경제)

`run_automation_lifecycle`가 기존 `engine.production`의 잔액 의존 증폭 `boost_by_balance`와 `softcap_start/softcap_power`를 **고정틱 실행에서** 처리한다. `accelerated=True`를 입력하더라도 해당 모델에서 생산율이 잔액에 따라 변하거나 소프트캡이 선언되면 점프하지 않고 매 틱 결과를 평가한다. `nonlinear_fixed_tick_fallbacks`와 `evaluation_mode=hybrid_with_nonlinear_fixed_tick_fallback`으로 해당 사실을 표시한다.

- 생산율 `ore_rate = 1 × (1 + 0.1×ore_balance)`, 매 틱 증가하는 자기강화 예제. ore 0에서 5회 생산 뒤 ore=6.1051.
- 실제로 계산된 성장률과 마일스톤 생산배율을 결합한다. 예약 환생에서 재화·마일스톤이 초기화되면 새 값으로 다시 계산.
- 원본 `engine.production`의 소프트캡 공식을 보존한다. 처음 활성화된 시점에 `softcap` 사건을 기록하며 활성 상태에서 벗어난 후 다시 진입하면 재기록한다.
- 소수승을 사용하는 소프트캡 생산율은 기존 `engine.production`과 동일하게 지정된 Decimal 정밀도로 계산하며, 그 **생산율 계산 구간에서만** `Inexact`를 허용한다. 이후 재화 정산 및 생산액 누적은 기존의 엄격한 `Inexact` 검사를 유지한다. 원본 게임의 JavaScript 숫자 연산과 정확한 비트 단위 동등성을 뜻하지 않는다.
- 틱 예산은 그대로 유지한다. 비선형 모델의 28일 자동 가속을 보장하는 것이 아니라, **잘못된 가속을 하지 않고 계산 가능한 범위만 정확하게 처리**하도록 확장한 것이다.

테스트는 고정틱/가속요청 결과의 전체 사건·잔액·환생·마일스톤/스냅샷 일치를 검증한다. 6개 원본 전체 게임 패리티/엄격 자동 밸런스 적격 변경 없음.

`python -m unittest tests.test_structural_nonlinear_fallback -v`
