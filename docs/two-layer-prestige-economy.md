# 두 계층 환생 경제: 재화·해금·보상·재투자 통합 검증

이 예제는 **새로 작성한 가상 경제**다. 원본 6개 게임의 수치를 복원한 결과가 아니다. 목표는 기존 `balance`의 실제 상태 전이를 통해 여러 환생 계층이 연결될 때 구매, 자원 유지, 리셋 후 재투자가 정확히 작동하는지 확인하는 것이다.

## 상태 구조

- 1단계: `ore` 기본 생산 → `drill` 구매 → `smelt` 환생 → 지속 재화 `cores` 획득. 이 환생은 `ore` 및 `drill`만 초기화한다.
- 2단계: `core_unlocked` 마일스톤 이후 `refinery` 생산시설 구매 → `crystals` 생산 → `resonator` 구매 → `transcend` 환생 → 지속 재화 `insight` 획득. 이 환생은 `crystals`, `refinery`, `resonator`만 초기화한다.
- 지속 효과: `cores`는 `ore` 생산 속도를, `insight`는 `crystals` 생산 속도를 증가시킨다. 이 규칙들은 **이 예제의 임의 설계값**이며 외부 증분형 게임에서 채굴한 값이 아니다.
- 해금 마일스톤은 이 엔진의 기존 계약에 따라 달성 후 리셋에도 유지된다. **계층 자체를 다시 잠그는 환생 모델이 아님**을 명시한다.

```sh
python -m balance simulate balance/examples/two-layer-prestige-economy.json --summary
python -m balance graph balance/examples/two-layer-prestige-economy.json --output /tmp/two-layer.dot
python -m balance policy-portfolio balance/examples/two-layer-prestige-economy.json balance/examples/two-layer-policies.json
python -m unittest discover -s tests -p 'test_balance_two_layers.py' -v
```

## 검증 기준

회귀 테스트는 같은 모델로 실제 구매·환생 이벤트를 발생시키고, 첫 `smelt`가 첫 `refinery`보다 빠르며, 첫 `refinery`가 첫 `transcend`보다 빠른지 확인한다. 두 번째 `transcend`와 반복 환생 사이 주기 또한 추적한다. 첫 환생 재화 `cores`가 두 번째 환생에서 삭제되지 않아야 하며, 두 번째 환생 보상 `insight`가 유지되어야 한다.

실제 이벤트가 없어 목표 미도달하면 0초로 간주하지 않는다. 방치 정책은 환생을 수행하지 않아 목표가 `null`로 표시되어야 한다. 정책별 초당 생산율과 잔고를 서로 혼동하지 않는다.

## 이 실험에서 증명하지 않는 것

- 외부 게임 6종의 독립 원본 실행 동일성
- 해금 취소·일부 환생 보상 소멸·상위 계층에 의한 하위 재화의 다층 초기화 등 더 일반적인 환생 규칙
- 스케줄 입력/오프라인/확률 이벤트의 실유저 플레이와의 일치
- 90초 실험 이후 무제한 성장의 안정성 또는 정책 최적성
- 사용자가 신규 게임에 자동 적용할 수 있는 수치의 승인

**증거 플래그:** 외부 게임 원본 인증 추가 0, E4/M3 승격 0, 엄격 자동 밸런싱 적격 증가 0. 다음 단계는 외부 런타임 관측과 모델 이벤트를 동일 시작 조건으로 비교하는 독립 검증 프로토콜이다.
