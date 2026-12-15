# 특정 생산기 전용 배율 업그레이드 지원 — 범용 경제 모델 확장

## 요청

유저가 수십 개 생산기·강화가 연결된 게임을 제공하고 "어떤 생산기에 얼마나 큰 배율 업그레이드를 추가할지 추천"받으려면, **특정 생산기만 강화하고 다른 생산기는 유지하는 효과**를 범용 계산 엔진 자체가 재현해야 한다.

기존에는 `action.multiplier`가 지정 재화의 최종 생산율 전체를 곱했다. 새로운 `action.boost_actions`는 지정 생산기 단위별 생산량에만 적용한다.

## 데이터 형식

```json
{
  "actions": {
    "drill": {"cost": {"coins": "1"}, "production": {"coins": "2"}},
    "excavator": {"cost": {"coins": "1"}, "production": {"coins": "3"}},
    "drill-upgrade": {
      "cost": {"coins": "10"},
      "max_level": 1,
      "boost_actions": {"drill": "3"}
    }
  }
}
```

이 경제에서 `drill-upgrade`를 1회 구매하면 **드릴의 생산량만 3배**, `excavator`는 그대로 유지한다. 같은 생산기에 여러 업그레이드가 있는 경우 서로 곱한다.

산식:

```text
rate[currency] =
  (
    base_rate[currency]
    + sum(producer_level
          * producer_per_level_currency
          * product(upgrade_target_factor ^ upgrade_level))
  )
  * product(global_currency_factor ^ upgrade_level)
  * balance_derived_boost
  -> currency_softcap
```

기존 기본 생산·가격·환생·틱 처리 순서는 변경하지 않는다. 구현에서는 가능한 업그레이드×생산기 **모든 조합을 검사하지 않고**, 현재 보유 업그레이드가 실제로 지정한 생산기 링크만 순회한다. 따라서 생산 함수의 대상 조회 작업량은 보유 업그레이드 수와 지정된 연결 수에 비례한다. 전체 실행시간·최적화 품질을 보장하는 벤치마크는 아니다.

## 검증

```sh
python -m unittest discover -s tests -p 'test_targeted_producer_effects.py' -v
```

수학 회귀 사례: 드릴 L2(레벨당2), 드릴용 강화 ×2/×3, 굴착기 L1(3), 기본 생산1, 전역 강화 ×2 → `(2×2×2×3 + 3 + 1)×2=56`.

**실제 마이닝한 TPT 1.3.1의 최초 P/p11/두 번째 P** 초기 모델에도 전용 p11 강화(가상)를 추가해 테스트한다. 추가 전에는 원본 UI에서 확인된 10.05초 두 번째 P 모델이 유지되고, 새 강화 뒤에는 해당 부분 모델의 두 번째 P가 빨라져야 한다. 이 가상 변경의 원본 브라우저 실행을 했다는 의미는 아니다.

## 다음 단계와 한계

이번 변경은 '특정 생산기를 강화'하는 **표현·계산 능력**을 추가한다. **이 PR은 기존 신규 업그레이드 추천기와 연결해** 명시된 최대 20개 생산기 후보 중 대상·배율·가격·해금 조건을 공동 탐색하고 예상 해금·구매 시각을 보고한다. 다만 전체 게임의 모든 생산기를 자동 발견하거나 임의 게임의 모든 원본 공식·장기 효과를 검증하지는 않는다.

원본 6게임 전체 동등성 인증0·자동 밸런싱 적격0을 유지한다. 현재 지원 모델 밖의 원본 특수 공식을 자체적으로 재현했다는 뜻이 아니다.
