# Antimatter Dimensions 웹 배포 분석

배포 커밋은 `6872931adbbfd33118a96a12d4d6d25ecd730013`이며, 커밋 메시지가 지목한 원본 `0b70035ab849f3d79c3a873e94171c62b3d08cf5`를 고정했다. 수치 엔진은 원본 패키지 잠금 파일의 `break_infinity.js 2.0.0`이다. 조사일은 2026-12-10 UTC다. [배포 커밋](https://github.com/IvarK/AntimatterDimensions/commit/6872931adbbfd33118a96a12d4d6d25ecd730013) · [고정 원본](https://github.com/IvarK/AntimatterDimensionsSourceCode/tree/0b70035ab849f3d79c3a873e94171c62b3d08cf5)

## 인벤토리와 진행

239개 코어·루프 JavaScript 파일의 경로와 SHA-256을 기록했다. 선택한 선언형 테이블과 등록 문장에서 766개의 후보를 식별했다. 그중 일반 업적 144개, 비밀 업적 32개, Normal/Infinity/Eternity Challenge 12/8/12개, 일반 Time Studies 62개, 자동 구매 클래스 23개, Currency 등록 25개, 네 묶음의 차원 28티어를 확인했다. 자동 구매 클래스에 여러 티어가 있는 경우도 있어 클래스 수를 런타임 인스턴스 수로 사용하지 않는다.

- `inventory.json`에는 후보별 고정 링크, 선언 위치, 리터럴 속성, 계산형 속성의 위치와 AST 타입을 담았다. 래퍼 함수가 받는 객체 리터럴은 인벤토리에 포함하되 실행 결과의 증거와 분리했다. 테이블 선택 추출이므로 동적 생성, 저장 이전, UI 전용 시스템 및 미검토 테이블은 추가 대상이다.
- `records.json`에는 정규화된 레코드 21개를 수록했다. 수식 9개 중 8개는 단위 범위를 격리해 실행 대조했고, Reality Machines는 소스 분기와 상한을 정규화했다. 기본 비용 56건, IP·EP 48건, 틱 50건, Dilation·IM 44건, IP·Replicanti 업그레이드 경계 48건을 대조했고 플레이 정책 3건은 모델 회귀 검사를 실행했다.
- 숫자가 다른 방식으로 구현된 구성과 전이, 스케일링의 전체 모집단은 미확정이다. 동적 콜백을 테스트에서 대체한 부분과 원본 함수 본문을 실행한 부분을 `verify.cjs`에서 구분할 수 있다.

## 생산·리셋·배율의 상호작용

```mermaid
flowchart TD
    AD8["Antimatter Dimension 8"] --> AD7["Antimatter Dimension 7"]
    AD7 --> AD1["하위 차원을 거쳐 Antimatter Dimension 1"]
    AD1 --> AM["Antimatter"]
    AM -->|구매| AD1
    AM -->|Big Crunch| IP["Infinity Points"]
    IP -->|Infinity Dimensions 구매| ID["Infinity Dimensions"]
    ID --> POWER["Infinity Power"]
    POWER -->|공통 배율| AD1
    IP -->|Eternity| EP["Eternity Points"]
    EP -->|Time Dimensions 구매| TD["Time Dimensions"]
    TD -->|Time Shards| TS["Free Tickspeed"]
    TS --> AD1
    EP -->|Reality| RM["Reality Machines · Glyphs"]
```

기본 차원 생산은 높은 티어부터 진행된다. 각 상위 티어는 하위 티어를 초당 환산의 1/10로 늘리고, 같은 틱에서 갱신된 1차원이 Antimatter를 생산한다. NC12에서는 생산 연결의 간격과 일부 차원의 수량 지수가 달라진다. 배율 경로는 공통·개별 곱, 여러 지수 효과, Dilation 및 Celestial 변형, 마지막 Alchemy Inflation 순서로 진행된다. Dilation은 결과 로그를 변환하므로 앞선 지수·곱셈과 임의로 순서를 바꾸면 결과가 달라진다. [차원 생산 및 배율](https://github.com/IvarK/AntimatterDimensionsSourceCode/blob/0b70035ab849f3d79c3a873e94171c62b3d08cf5/src/core/dimensions/antimatter-dimension.js)

Dimension Boost와 Galaxy를 거쳐 Big Crunch, Eternity, Reality로 리셋 깊이가 증가한다. Big Crunch는 Dimension Boost·Antimatter Galaxy를 초기화하지만 Replicanti Galaxy 유지량에는 Achievement 95, Time Study 33, Pelle 업그레이드 예외가 있다. Galaxy는 기본 선형 요구량에 Distant 구간에서 이차 항을 추가하고, Remote 구간에서는 그 결과에 지수 배율을 곱한다. [Big Crunch](https://github.com/IvarK/AntimatterDimensionsSourceCode/blob/0b70035ab849f3d79c3a873e94171c62b3d08cf5/src/core/big-crunch.js) · [Galaxy](https://github.com/IvarK/AntimatterDimensionsSourceCode/blob/0b70035ab849f3d79c3a873e94171c62b3d08cf5/src/core/galaxy.js)

## 부분 시뮬레이션

신규 저장의 10 Antimatter에서 1·2티어 차원만 대상으로 5분씩 실행했다. 33ms 틱, 고정 Tickspeed, 기본 10개 묶음 배율을 사용했다. 매 틱에 정책별로 각 유효 티어를 최대 한 번 구매한다. 업적, 추가 티어·Tickspeed 구매, 자동 구매 설정, 오프라인 진행, 구매로 인한 다른 플래그·시스템 변화는 후속 범위다. 이 수치는 모델의 정책별 결과다.

| 정책 | 첫 1티어 | 첫 2티어 | 300초 보유 AM |
|---|---:|---:|---:|
| 구매 없는 방치 | 미구매 | 미구매 | 10 |
| 1티어 구매 | 0초 | 미구매 | 5,433.117 |
| 2티어 우선 후 1티어 | 0초 | 33.363초 | 47,711.415 |

민감도는 기본 비용과 생산 배율을 각각 ±10%에서 조합했다. 비용이 10% 오르면 시작 자금 10으로 첫 가격 11을 지불할 수 없고 외부 생산원이 없어서 세 생산 배율 모두 성장하지 않았다. 기준 비용에서 생산 배율을 0.9→1.0→1.1로 바꾸면 첫 2티어 구매는 37.059→33.363→30.327초였고, 300초 보유량은 각각 약 5,396→47,711→111,869였다. 가격·묶음 경계와 재구매 시점이 고정 시점 보유량에 비선형 영향을 줄 수 있음을 보여주는 부분 실험이다.

## 재현

저장소 밖 작업 공간에 고정 원본을 읽기 전용 분석 재료로 다운로드한다. 분석 저장소는 원본 코드를 포함하지 않는다.

```sh
mkdir -p /workspace/work/ad-pin /workspace/work/ad-deps
curl -fsSL https://codeload.github.com/IvarK/AntimatterDimensionsSourceCode/tar.gz/0b70035ab849f3d79c3a873e94171c62b3d08cf5 -o /workspace/work/ad-pin.tar.gz
tar -xzf /workspace/work/ad-pin.tar.gz --strip-components=1 -C /workspace/work/ad-pin
npm install --cache /workspace/work/ad-npm-cache --prefix /workspace/work/ad-deps --no-audit --no-fund acorn@8.15.0 break_infinity.js@2.0.0
export NODE_PATH=/workspace/work/ad-deps/node_modules
node games/ad/inventory.cjs /workspace/work/ad-pin | cmp - games/ad/inventory.json
node games/ad/verify.cjs /workspace/work/ad-pin
node games/ad/model.cjs | cmp - games/ad/growth-sample.json
node games/ad/model.cjs --sensitivity | cmp - games/ad/sensitivity.json
```

다음 대조 대상은 최초 Dimension Boost와 Galaxy의 구매·리셋 전이, Infinity Dimension과 Replicanti의 해금·자동화, Reality 이전과 이후의 RM 경계다. UI 이벤트와 실제 저장을 추가하면 코드만으로 분류하기 어려운 경우에 관측 근거를 붙일 수 있다.

## Dimension Boost·Galaxy 원본 요구/구매 조건 경계 (2026-12-11)

[고정 원본 두 클래스 660개 경계 실행](../../reports/ad-boost-galaxy-native-gates-20261211.md) · [원본 JSON](boost-galaxy-native-gates-samples.json) · `NODE_PATH=../work/ad-deps/node_modules node games/ad/boost-galaxy-native-gates.cjs ../work/ad-pin --check`. 첫 Boost 요구 4차원 20개, 첫 Galaxy 8차원 80개; Boost 4회 후 8차원 요구 수량이 증가하고 Galaxy 100/800부터 Distant/Remote 수량 스케일링. NC8/EC6/IC7 등의 구매 제한을 소스 Getter VM으로 검증. 분리된 주입 상태 E2/M1이며 정상 플레이·전체 구매/리셋·M3 아님.

## 원본 Boost·Galaxy 요청→리셋 함수 통합 (2026-12-11)

[공식 버전 고정 Boost/Galaxy 진입·초기화 8조건](../../reports/ad-boost-galaxy-native-reset-20261211.md) · [관측 JSON](boost-galaxy-native-reset-samples.json). 원본 4차원20개 첫 Boost는 Boost1/AM10, 원본 8차원80개 첫 Galaxy는 Galaxy1/기존 Boost0/AM10으로 전이한다. Ra·NC8 차단 시 초기화 이벤트 없음. 원본 요청 및 reset 본문은 실행했지만 Currency/Dimensions.reset/도전/UI는 중립 스텁이므로 E3/M1이며 정상 게임 경과시간·전체 저장/브라우저·M3 증거는 아니다.
