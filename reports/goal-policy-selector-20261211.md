# 목표 시간 기반 정책 선택기 — M2 근거 제한 프로토타입 (2026-12-11)

## 목적

기존 `balance fit`은 사용자가 정의한 새 게임 시뮬레이터의 파라미터를 역산한다. 이 도구는 그와 **다른 작업**을 한다: 검증 범위를 명시한 외부 증분형 게임 원본 부분 실행(M2)의 **이미 관측된 정책** 가운데 사용자의 목표 해금 시간에 맞는 정책을 찾는다.

[실행 코드](../growth-models/goal_policy_selector.py) · [회귀 테스트](../tests/test_goal_policy_selector.py) · [고정 구간 증거](../growth-models/segment-registry.json) · [비교 가능한 출발 상태 묶음](../growth-models/multi-goal-frontiers.json)

**사용 가능한 범위:** CE 240초 CPU/Base, DD 성체 Dragon 이후 Fire2/4/5 4시간, Shark 120초 레벨·s1. 이 범위 밖의 게임·목표 이벤트는 오류로 차단한다. 새 원본 실행·보간·성장률 예측·새로운 업그레이드 가격 변경은 하지 않는다.

## 사용법

저장소 루트에서 실행한다.

```sh
# CE CPU 135초, Base 140초 이내 (둘 다 관측된 정책만)
python growth-models/goal_policy_selector.py \
  --segment ce-cpu-base-reserve-240s \
  --goal first_cpu=135 --goal first_base=140

# CE에서 Base 우선 목표를 택하면 다른 정책이 선택될 수 있음
python growth-models/goal_policy_selector.py \
  --segment ce-cpu-base-reserve-240s \
  --goal first_base=135 --goal first_cpu=150

# DD Fire1 미보유 주입 상태의 단기/장기 Gold 동시 제약
python growth-models/goal_policy_selector.py \
  --segment dd-post-adult-fire2-4-5-14400s --cohort fire1-false \
  --goal gold_20m=150 --goal gold_1e9=3000

# Shark Lv.5 100초 이내 + 실험 내 구매/리셋 명령 총수 66 이하
python growth-models/goal_policy_selector.py \
  --segment shark-investment-prestige-120s \
  --goal shark_level_5=100 --action-cap 66

# 관측 구간 내 어느 정책도 첫 Prestige를 달성하지 못한 사례
python growth-models/goal_policy_selector.py \
  --segment shark-investment-prestige-120s --goal prestige_available=120
```

각 명령은 `--output path.json`을 지정하면 파일로 저장한다. 결과의 `best_observed_policy_id`가 `null`이면 **현재의 제한된 정책과 관측 창에서** 조건 충족 정책이 없다는 뜻이지 실제 게임에서 불가능하다는 뜻이 아니다.

## 원본 관측에서 결정 가능한 사례

| 동일 시작 조건·목표 제약 | 선정된 관측 정책 | 근거 |
|---|---|---|
| CE CPU ≤135초, Base ≤140초 | `cpu-first` | CPU 129.822초, Base 136.983초 |
| CE Base ≤135초, CPU ≤150초 | `base-first` | Base 134.574초, CPU 144.111초 |
| DD Fire1 미보유, Gold 2천만 ≤120초, 10억 ≤6000초 | `fire1-false-2-4` | 116초, 5671초 |
| DD Fire1 미보유, Gold 2천만 ≤150초, 10억 ≤3000초 | `fire1-false-2-4-5`와 `fire1-false-5-4-2` | 147초, 2766.5초 동률 |
| Shark Lv.5 ≤100초 | `s1-repeat`, `s1-repeat-reset-first` | 93.4667초·120초 내 Prestige 미도달 |
| Shark 첫 Prestige ≤120초 | 선정 없음 | 4정책 모두 해금 시각 `null` |

마지막 Shark의 두 정책은 동일한 120초 출력이지만 아직 Prestige가 해금되지 않았기 때문에 리셋 정책의 타당성은 검증할 수 없다.

## 보수적 사용 규칙

1. **단일 게임·동일 고정 버전:** 다른 게임의 93초와 136초를 절대 난이도 우열로 비교하지 않는다.
2. **동일 출발 상태:** DD Fire1 보유 여부는 사전에 별도 `--cohort`로 지정해야 하며 선택하지 않으면 오류를 반환한다.
3. **동일 관측 시간 단위:** 미관측 목표 `null`은 0초·무한대·게임상 불가능으로 취급하지 않는다. 기한을 넘긴 *관측된* 시간과 관측되지 않은 시각은 별도 사유로 출력한다.
4. **의사결정 정책의 조작 예산:** `--action-cap`은 현재 Shark 정책의 원본 실행에서 기록한 레벨·s1·리셋 스크립트 호출 합계다. 실제 인간의 수동 클릭·오토마우스/자동화 호출 및 반응 시간과 동등하지 않다. 호출 횟수가 확인되지 않은 CE/DD는 이 제약을 주면 선정 불가 처리한다.
5. **목표 우선순위:** `--goal`을 지정한 순서대로 **사전식(lexicographic)** 순위를 매긴다. 게임의 전역 최적 전략이나 재미/피로도 최적화가 아니다.
6. **밸런싱 적용 게이트:** 선택 결과는 외부 게임의 **M2 관측값에 대한 정책 검색**일 뿐 새 게임 경제수치를 승인하지 않는다. `automatic_balance_ready=false` 유지. 게임 수치를 바꾸려면 기존 `python -m balance fit`에 사용자 승인된 모델과 목표를 제공해 별도로 검증해야 한다.

## 이번 작업에서 검증하는 기능

- 허용된 게임별 목표만 입력받고 미지 이벤트·잘못된 기한·비유한 값은 오류.
- 하나의 출발 상태 내부에서만 정책을 비교하고 Fire1의 서로 다른 주입 상태가 섞이는 것을 차단.
- 두 목표 모두 만족하는 정책이 있는지 판단하되 한쪽 미도달이라도 임의 시간으로 치환하지 않음.
- 정책별 원본 기록의 고정 이벤트 시간에 대해 사전식 정렬 및 동률 재현.
- 구매 횟수 정보가 없으면 조작 예산을 가정하지 않음.
- 기존 E/M 판정과 수치 자동 승인 게이트를 변경하지 않음.

실행 테스트: `python -m unittest discover -s tests -v` 및 GitHub Actions의 세 게임 CLI smoke scenarios.

## 다음 단계

1. 첫 **정상 플레이 참조(M3)** 구간 한 개를 확보해 이 선택기의 M2 선택 결과와 독립적으로 대조한다.
2. 사용자 게임의 경제 모델은 기존 `balance fit`으로 목표 도달 시간을 역산하고, 시뮬레이션과 민감도를 확인한다.
3. 외부 게임으로부터 얻는 투자 정책의 구조적 패턴과, 사용자 게임에서 확정할 가격·생산·보상 수치는 명확히 분리한다.
