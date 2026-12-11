# Prestige Tree Rewritten 최초 Prestige: 원본 getResetGain→canReset→doReset 11개 경계 (2026-12-11)

## 목적과 원본

초기 Prestige(P) 획득이 가능한 **10 Points 경계**와 보상 계산·리셋 후 최종 필드를 고정 배포의 원본 함수로 직접 검증했다. 이전 [8계층 원본 rowReset 연쇄](tpt-early-integrated-rowreset-20261211.md)는 **리셋 후 저장 상태**를 조사했지만 실제 엔진의 **진입·획득·지불·전역 점수 초기화**를 호출하지 않았다. 이번 시험에서는 `getResetGain`, `canReset`, `doReset`, `rowReset`, `addPoints`, 원본 `sc.js` 소프트캡 및 p계층의 `startData/baseAmount/exponent/gainMult/gainExp/doReset`을 한 VM에서 연결했다.

[11개 원본 경계 및 시작·종료 상태 JSON](../games/tpt/first-prestige-native-gates-samples.json) · [재생 코드](../games/tpt/first-prestige-native-gates-probe.cjs). 실행: `node --expose-internals games/tpt/first-prestige-native-gates-probe.cjs --check`.

고정 원본의 [layers.js](https://jacorb90.me/Prestige-Tree/js/layers.js)에서 최초 요구값 **10 Points**, 기본 지수 **0.5**, 기본 gainMult/gainExp **1**을 실제 함수 실행으로 검증했다. 일반 보상 경계에서 `floor((Points/10)^0.5)`가 성립한다. 원본 소프트캡 함수도 실제 호출되지만 아래의 소규모 값에서는 소프트캡 구간에 들어가지 않는다.

## 결과

| 시작 Points | 리셋 가능 | 원본 보상 P | 실행 후 남은 Points | 실행 후 누적 P |
|---:|---|---:|---:|---:|
| 0 | 아니요 | 0 | 0 | 0 |
| 9 | 아니요 | 0 | 9 | 0 |
| 9.99 | 아니요 | 0 | 9.99 | 0 |
| **10** | **예** | **1** | **0** | **1** |
| 11 | 예 | 1 | 0 | 1 |
| 39.99 | 예 | 1 | 0 | 1 |
| **40** | **예** | **2** | **0** | **2** |
| 40.000001 | 예 | 2 | 0 | 2 |
| **90** | **예** | **3** | **0** | **3** |
| 100 | 예 | 3 | 0 | 3 |
| **1000** | **예** | **10** | **0** | **10** |

총 **11개** 주입 상태 중 **8개**에서 첫 Prestige가 성공했고, 요구값 미만 3개는 원본 `doReset`이 리턴하여 시작 상태가 유지됐다.

성공 경로에서 `player.p.points/best/total`은 각각 이번 보상만큼 증가했고, `player.p.unlocked`는 true, `player.points`는 0, 활성 도전은 null로 바뀌었다. `pseudoUpgs=[77]`도 유지됐다.

**이 결과의 의미는 '주입된 각 Points에서의 첫 리셋 결과'**다. 10 Points에 도달하는 실제 플레이 시간은 전혀 측정하지 않았다. 원본에서 40 Points를 확보할 때까지 기다리는 것이 최적이라는 뜻도 아니다. `40 Points → P2`는 보상량과 대기비용을 비교할 수 있는 **후속 정책 후보**를 제공한다.

## 제외·대체한 부분

- 공통 `updateMilestones`, `updateAchievements`, `completeChallenge`, `updateTemp`의 부수효과는 **호출 기록 스파이**로 대체했다. 원본 함수 진입과 실행 순서는 실제로 확인했다.
- 원본 전체 `ROW_LAYERS` 중 **P(0행) 1개만** 등록했고 `rowReset("side")`은 빈 행으로 주입했다. 다른 레이어의 리셋·업적 부수효과를 종단 검증하지 않는다.
- 게임 초기 점수 생산/업그레이드 구매/수동 클릭, 진화된 성장 배율, 자동화, 저장·오프라인 및 정상 해금의 실제 시간 진행은 포함하지 않았다.
- 첫 Prestige의 기본 상황만 검사했고 p 업그레이드, 다른 계층, 대형 소프트캡, 재차 리셋의 보존 효과는 미검증이다.

**증거 해석:** 원본 요구량·보상 계산·첫 Prestige 전체 공통 리셋 명령의 선택적 E3 부분 전이가 재현됐다. **M3 정상 플레이 구간, 10 Points 도달 시간, 전체 game reset 시스템 또는 사용자 게임 자동 밸런싱 준비를 인증한 것은 아니다.**

기존 DD/TPT/CE/Shark/IMR/AD의 7개 부분 성장 구간·33정책과 2,551개 정규화 레코드/47개 대표 수식은 이 원본 경계 검증만으로 바뀌지 않는다. 후속: **실제 초기 점수 생산·P11 구매 명령·두 번째 Prestige까지의 원본 정상 진행 및 원본 화면 체크포인트 비교**가 필요하다.
