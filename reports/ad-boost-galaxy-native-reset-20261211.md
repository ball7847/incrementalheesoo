# Antimatter Dimensions: 원본 Boost·Galaxy 구매 요청/리셋 결합 8경계 (2026-12-11)

## 원본·함수와 정확성 범위

고정 공식 원본 [IvarK/AntimatterDimensionsSourceCode 0b70035](https://github.com/IvarK/AntimatterDimensionsSourceCode/tree/0b70035ab849f3d79c3a873e94171c62b3d08cf5)의 `src/core/dimboost.js`와 `src/core/galaxy.js`를 SHA-256으로 검증한 뒤 실제 클래스를 VM에서 평가했다.

[재현 코드](../games/ad/boost-galaxy-native-reset.cjs) · [고정 원본 호출 결과 JSON](../games/ad/boost-galaxy-native-reset-samples.json).

실제로 실행한 원본 함수는 `DimBoost.requirement` / `Galaxy.requirement` / `requestDimensionBoost` / `requestGalaxyReset` / `softReset` / `skipResetsIfPossible` / `galaxyReset`이다. 첫 Boost/첫 Galaxy에서 필요한 4차원20개·8차원80개 수량 경계를 각각 미달/일치/초과 상태로 대조했다.

**외부 하위 엔진은 중립 모킹**했다. `AntimatterDimensions.reset`, `Currency.antimatter`, `resetTickspeed`, `resetChallengeStuff`, EventHub·Tutorial 및 업적/Perk/도전 상태를 독립 스텁으로 설정했다. 따라서 이는 원본 요청 함수와 리셋 함수의 **부분 통합 E3/M1**이며, 실제 게임의 정상 플레이 경로·전체 리셋 내부 결과·저장 복귀·소요 시간·M3를 증명하지 않는다.

## 원본 요청 함수의 구매 가능성 경계

| 조건 | 요청 승인 | 원본 호출 이후 |
|---|---|---|
| Boost: 4차원 19개 | 거절 | Boost 0, 자원·차원 그대로 |
| Boost: 4차원 20개 | 승인 | Boost 1, AM 10, 차원 초기화 호출1 |
| Boost: 4차원 21개 | 승인 | Boost 1, 동일 초기화 |
| Boost: Ra 실행·4차원 20개 | 거절 | 요구 수량 충족에도 변화 없음 |
| Galaxy: 8차원 79개 | 거절 | Galaxy 0 |
| Galaxy: 8차원 80개 | 승인 | Galaxy 1, AM 10, 차원 초기화 호출1 |
| Galaxy: 기존 Boost 4·8차원 80개 | 승인 | Galaxy 1, Boost 0 |
| Galaxy: NC8 진행·8차원 80개 | 거절 | 수량 충족에도 변화 없음 |

위 정책의 시작 AM은 합성 1e12이며, reset 결과 AM10은 중립 `Currency.antimatter.reset` 모킹의 시작값이다. 정식 저장 상태의 모든 내부 필드 보존을 검증한 것은 아니다.

## 실제 원본 이벤트 순서

- Boost 성공: `DIMBOOST_BEFORE` → 원본 `softReset`의 카운트·하위 리셋 호출 → `DIMBOOST_AFTER`.
- Galaxy 성공: `GALAXY_RESET_BEFORE` → Boost 초기화 → `softReset(0)` 내 `DIMBOOST_BEFORE`·`DIMBOOST_AFTER` → `GALAXY_RESET_AFTER`.
- 구매 거절: 리셋/차원 초기화/틱스피드 초기화/EventHub 발송 없음.

특히 **Galaxy는 기존 Dimension Boost 4개를 0으로 초기화**하는 경로를 원본 `galaxyReset`에서 실행하여 확인했다. 보상·초기화의 순서는 비용 요구 조건과 별도 설계 변수이며, 불충분한 보유 수량과 도전 잠금은 서로 다른 차단 원인이다.

## 남은 중요한 공백

Dimension 1~8의 실제 초기 구매 → 생산 사슬 → 4차원20개/8차원80개를 정상 경로에서 확보하는 시간축은 여전히 미측정. 원본 전체 AntimatterDimensions 객체·Currency·UI/브라우저를 동작시킨 것이 아니므로 **독립 정상 실행 참조·M3/자동 밸런스 적격은 0**이다.

```sh
mkdir -p ../work/ad-pin ../work/ad-deps
curl -fsSL https://codeload.github.com/IvarK/AntimatterDimensionsSourceCode/tar.gz/0b70035ab849f3d79c3a873e94171c62b3d08cf5 -o ../work/ad-pin.tar.gz
tar -xzf ../work/ad-pin.tar.gz --strip-components=1 -C ../work/ad-pin
npm install --prefix ../work/ad-deps --no-audit --no-fund acorn@8.15.0 break_infinity.js@2.0.0
NODE_PATH=../work/ad-deps/node_modules node games/ad/boost-galaxy-native-reset.cjs ../work/ad-pin --check
```

원본 코드·전체 에셋/저장 데이터는 분석 저장소에 커밋하지 않았다.
