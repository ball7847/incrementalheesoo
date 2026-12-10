# DodecaDragons: Dragon 단계 업그레이드 및 Fire 탭 해금 원본 37건

고정 배포 기준: [공식 Dragon 코드](https://demonin.com/games/dodecaDragons/scripts/dragon.js) · [Fire 코드](https://demonin.com/games/dodecaDragons/scripts/fire.js) · [상수](https://demonin.com/games/dodecaDragons/scripts/constants.js), [고정 결과 37개](../games/dd/dragon-threshold-samples.json). 원본 Decimal 엔진을 사용하며 각 배포 파일은 기존 SHA-256과 대조한다. [재실행](../games/dd/dragon-threshold-probe.cjs) `--check`.

## 조사 방법

- Dragon 업그레이드 `upgradeDragon(x)` **x=1~10**에 대해 각 해당 Gold 요구량의 아래(제곱근)·정확한 임계값·위(2배) 세 상태를 독립 주입하여 **30회 원본 함수를 직접 호출**했다.
- Dragon 해금 `unlockDragon`, Fire 탭 해금 `buyFireUpgrades` 각각 아래·정확·위 상태를 독립 호출하여 **6회 추가**했다.
- 정상 UI 단계 제약을 제거하고 **Stage 0에서 upgradeDragon(1)을 직접 호출**하는 1회 경계 시나리오를 포함해 총 **37건**.
- DOM 객체는 필요한 텍스트·스타일 필드만 스텁으로 넣고, 원본 `addUnlock`의 복잡한 UI·업적 전파 대신 `game.unlocks` 증가만 스텁 처리했다. 실제 퀘스트/업적·타이밍·정상 플레이 진입 경로는 이 실험 범위 밖이다.

## 요구 Gold와 원본 단계 변동

| `upgradeDragon(x)` | 구매 시 결과 Stage | 요구 Gold | 성공 시 Gold 차감 |
|---:|---:|---|---|
| 1 | 2 | 2.5e6 | **차감** |
| 2 | 3 | 1e12 | **차감** |
| 3 | 4 | 1e25 | **차감** |
| 4 | 5 | 1e150 | **차감** |
| 5 | 6 | e1.5e11 | **차감 없음** |
| 6 | 7 | e1e55 | **차감 없음** |
| 7 | 8 | e1e200 | **차감 없음** |
| 8 | 9 | ee35000 | **차감 없음** |
| 9 | 10 | ee1.75e6 | **차감 없음** |
| 10 | 11 | ee1.5e9 | **차감 없음** |

표기 `eX` / `eeX`는 원본 대수 수치 라이브러리의 숫자 표기를 따른다. 각 단계에서 요구 Gold 아래의 상태는 단계가 바뀌지 않았고, 임계값 이상에서는 표의 결과 Stage로 바뀌었다.

## 초기 해금 명령

| 명령 | 최소 Gold | 임계값에서 Gold 차감 | unlocks |
|---|---:|---:|---:|
| `unlockDragon()` | 200 | 200 | +1 |
| `buyFireUpgrades()` | 5,000 | 5,000 | +1 |

동일 Gold 값에서도 명령별 고유 UI 조건과 해금 순서를 거쳐야 실제 게임에서 호출할 수 있다. 이 테스트는 각 함수의 자산/상태 분기만 직접 호출한다.

## 설계상 중요 지점

- **Gold 요구량은 항상 소비량을 의미하지 않는다.** Dragon 업그레이드 5~10은 재화를 충분히 보유해야 하지만, 정상 실행 시 Gold가 감소하지 않는 명시적 소스 경로다. 비용 모델에서 요구량을 곧 지출량으로 처리하면 후기 경제를 크게 잘못 재현한다.
- **단계 순서 검증은 UI에서 담당할 수 있다.** `upgradeDragon(x)` 자체는 현재 `dragonStage`가 x인지 확인하지 않는다. 실제 소스 함수 직접 호출에서는 Stage 0에서도 `upgradeDragon(1)` 호출이 Stage 2로 변화시켰다. 이것은 UI나 정상 플레이에서 해당 건너뛰기가 가능하다는 증거가 아니다.
- **해금과 강화의 서로 다른 소비·갱신 정책**을 별도 이벤트로 모델링해야 한다. Gold 200 Dragon 해금, Gold 5,000 Fire 탭 해금, Gold 2.5e6 성체 Dragon 단계 변경은 독립 처리한다.

## 한계

지속 생산, Fire 획득, Dragon 성장 시간, 임의 입력 조작에 따른 정상 진행 가능성, UI 버튼 노출/숨김, 오프라인 진행, 고차원 수치 정확성의 모든 경계를 검증하지 않았다. 주입 상태의 원본 함수 실행만 37회 수행했다. 기존 6게임 정규화 레코드 2,551건·대표 수식 47개 및 자동 밸런싱 준비 판정은 그대로다.
