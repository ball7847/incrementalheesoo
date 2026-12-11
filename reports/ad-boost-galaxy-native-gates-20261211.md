# Antimatter Dimensions 원본 Dimension Boost·Galaxy 요구/구매 경계 660개 (2026-12-11)

## 출처 및 재현 범위

- 공식 고정 원본: [IvarK/AntimatterDimensionsSourceCode 커밋 0b70035](https://github.com/IvarK/AntimatterDimensionsSourceCode/tree/0b70035ab849f3d79c3a873e94171c62b3d08cf5)
- 실제 실행 코드: [boost-galaxy-native-gates.cjs](../games/ad/boost-galaxy-native-gates.cjs)
- 해시 검증된 원본 상태 결과: [boost-galaxy-native-gates-samples.json](../games/ad/boost-galaxy-native-gates-samples.json)
- 원본 클래스: `src/core/dimboost.js`의 `DimBoostRequirement`·`DimBoost`, `src/core/galaxy.js`의 `GalaxyRequirement`·`Galaxy`.
- 수치 엔진: 원본 의존성 `break_infinity.js@2.0.0`.

원본 클래스 getter를 VM 안에서 직접 실행했으며 구간 경계 `requiredAmount-1`, `requiredAmount`, `requiredAmount+1`에 보유 차원 수를 대입해 `isSatisfied` 판정을 실행했다. 표본은 10개 조건 집단 × (DimBoost 요구 11개 + Galaxy 요구 11개) × 3개 경계 = **660개 원본 함수 관측**이다.

각 조건 집단은 기본, NC10, EC5, IC5 완료, NC8, EC6, IC7, IC1, Ra, Infinity 목표 초과다. 다른 미해금 효과는 별도 명시한 중립 스텁으로 처리했다. `normal_play_verified=false`, `independent_reference_crosscheck=false`, `M1/E2`, `automatic_balance_ready=false`. **정상 게임 도달 시간, 전체 리셋 상태, UI 버튼 실행, Infinity 달성을 의미하지 않는다.**

## 기본 조건의 원본 요구량

| 현재 Dimension Boost | 필요한 차원 티어 | 필요한 총 개수 |
|---:|---:|---:|
| 0 | 4 | 20 |
| 1 | 5 | 20 |
| 2 | 6 | 20 |
| 3 | 7 | 20 |
| 4 | 8 | 20 |
| 5 | 8 | 35 |
| 6 | 8 | 50 |
| 7 | 8 | 65 |
| 8 | 8 | 80 |

| 현재 Galaxy | 다음 요구 차원 | 원본 요구 수량 | 원본 비용 유형 |
|---:|---:|---:|---|
| 0 | 8 | 80 | Normal |
| 1 | 8 | 140 | Normal |
| 2 | 8 | 200 | Normal |
| 99 | 8 | 6,020 | Normal |
| 100 | 8 | 6,082 | Distant |
| 101 | 8 | 6,146 | Distant |
| 799 | 8 | 538,720 | Distant |
| 800 | 8 | 541,262 | Remote |
| 801 | 8 | 543,814 | Remote |

요구량은 구매 비용에 해당하는 **상위 차원 보유 수량**이며 지불하는 Antimatter 통화량이 아니다. 원본 함수가 요구 수량과 구매 가능 조건을 반환했다는 사실만 측정했다.

## 조건별 구매 허용 판정

10개 조건 집단 중 NC8에서는 Galaxy 구매가 차단되며, EC6 및 IC7에서도 Galaxy 구매가 차단된다. IC1의 Dimension Boost는 2개 상한, NC8에서는 5개 상한이 적용된다. Ra에서는 Dimension Boost 구매가 차단된다. Infinity 목표 초과이면서 Break Infinity가 비활성화된 경우 두 구매 모두 차단된다. **조건부 규칙은 원본 클래스의 `canBeBought`를 실행한 결과**이며 해당 도전의 실제 도달/해금 경로를 의미하지 않는다.

## 기획적으로 재사용 가능한 제한적 패턴

Dimension Boost는 초반에 요구 차원 티어(4→5→6→7→8)가 높아지고, 8티어 이후에는 필요한 수량이 증가한다. Galaxy는 8티어 수량 기준을 유지하면서 Normal→Distant→Remote 비선형 스케일이 적용된다. 도전 중에는 같은 재화와 차원 보유량이어도 **구매 자체가 불허**될 수 있다. 즉, 비용과 구매/해금 자격을 별개 시스템으로 다뤄야 한다.

## 다음 단계와 재현

```sh
mkdir -p ../work/ad-pin ../work/ad-deps
curl -fsSL https://codeload.github.com/IvarK/AntimatterDimensionsSourceCode/tar.gz/0b70035ab849f3d79c3a873e94171c62b3d08cf5 -o ../work/ad-pin.tar.gz
tar -xzf ../work/ad-pin.tar.gz --strip-components=1 -C ../work/ad-pin
npm install --prefix ../work/ad-deps acorn@8.15.0 break_infinity.js@2.0.0
NODE_PATH=../work/ad-deps/node_modules node games/ad/boost-galaxy-native-gates.cjs ../work/ad-pin --check
```

다음 실제 성장 모델 작업은 신규 게임 상태→Dimension 4~8 생산·구매→Boost와 Galaxy 실제 구매 `requestDimensionBoost/requestGalaxyReset`→차원 초기화→Big Crunch의 정상 연속 시간축이다. 현재 2티어 단순 모델의 최대 Antimatter를 Infinity 도달로 외삽하면 안 된다.
