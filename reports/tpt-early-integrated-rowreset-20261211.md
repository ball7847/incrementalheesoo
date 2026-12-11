# Prestige Tree Rewritten: 원본 rowReset→8계층 doReset→실제 필드 초기화 통합 (2026-12-11)

## 목적

이전의 28개 `doReset` 메서드 **개별 호출/부수효과 스파이**를 넘어, 고정된 원본 `rowReset`이 여러 계층을 어떤 순서로 호출하고 원본 `layerDataReset`이 **최종 저장 필드**를 어떻게 바꾸는지 실제 실행으로 검증했다.

[고정 배포 게임 코드](https://jacorb90.me/Prestige-Tree/), [검증 스크립트](../games/tpt/early-integrated-rowreset-probe.cjs), [24개 시작·종료 상태 및 원본 함수 호출 내역](../games/tpt/early-integrated-rowreset-samples.json). 실행: `node --expose-internals games/tpt/early-integrated-rowreset-probe.cjs --check`.

## 통합 원본 함수

- 고정 배포 `js/game.js`: **실제 `rowReset`, `layerDataReset`, `resetBuyables`** 함수 본문을 실행.
- 고정 배포 `js/layers.js`: p/b/g/t/e/s/sb/sg **8개 원본 계층의 `startData`와 `doReset`** 본문을 소스 AST에서 추출하여 실행.
- `js/utils.js`: 실제 `layOver`, `getStartBuyables`, `getStartChallenges`, `getStartClickables`.
- `js/mod.js`: 실제 `alwaysKeepTheseVariables` 배열. 숫자 연산은 원본 `break_eternity.js` 사용.

시뮬레이터는 검증된 원본 정의의 **초기 0~2행 8개 계층**만 레지스트리에 등록한다. 구매/도전/클릭 가능 ID는 각 원본 선언의 숫자 ID에서 추출해 초기화 객체를 만들었으며, 실제 효과나 정상 구매 경로는 실행하지 않았다.

## 입력과 결과

각 케이스에서 8개 계층에 동일한 **가상 상태**를 주입했다: `points=99`, `best=199`, `upgrades=[11,12]`, `milestones=[0,1]`, `activeChallenge=31`, `spentOnBuyables=8`, `first=123`, `unlocked=true`. Space는 `spent=15`, `buyables[11]=3`, Generator는 `power=27`로 시작한다. 이는 **정상 플레이에서 만들어졌다고 검증된 상태가 아니다.**

- 주체 `t`(2행), `q`/`h`(3행), `ma`(6행) × 마일스톤·업적 상태 6종 = **24개 독립 상태**.
- 원본 `rowReset` 호출 **72회**, 원본 계층 `doReset` 호출 **192회**, 실제 필드를 변경하는 `layerDataReset` 호출 **162회**를 기록했다.
- 실제 실행 순서는 소스 등록 순서를 유지한 **2행→1행→0행**, 동일 행에서는 소스 선언 순서를 따른다.
- `activeChallenge`는 실행한 전체 계층에서 null로 바뀌었다. `first=123`·`unlocked=true`와 원본 항상 보존 대상 `pseudoUpgs=[77]`은 보존됐다.

### Space의 최종 필드 보존

| 주체 | 주입 상태 | 최종 `s.upgrades` | 최종 `s.spent` | 최종 `s.buyables[11]` | 최종 `s.spentOnBuyables` |
|---|---|---|---:|---:|---:|
| q (3행) | 없음 | [] | 0 | 0 | 0 |
| q (3행) | q0 | [] | 0 | 0 | 0 |
| q (3행) | q2 | [11,12] | **15** | **3** | 0 |
| q (3행) | q0 + q2 | [11,12] | **15** | **3** | 0 |
| h (3행) | q2 | [11,12] | **15** | **3** | 0 |
| ma (6행) | q2 | [11,12] | **0** | **0** | 0 |
| q (3행) | a41+a64 | [11,12] | 0 | 0 | 0 |
| t (2행) | 조건 없음 | [11,12] | 15 | 3 | 8 |

위 결과에서 `q2`가 있는 **q/h 리셋**만 Space의 `spent`, `buyables` 보존 목록을 추가했다. `ma` 리셋에서는 `upgrades`만 보존됐다. `spentOnBuyables`은 다른 값과 구분하여 일반 리셋 후 실제 0으로 확인했다.

### 이벤트 순서에서 발생하는 유의점

- **같은 행**의 `t` 리셋이더라도 `rowReset(2)`는 해당 행의 활성 도전을 종료한다. 다만 해당 행의 `layerDataReset`은 실행되지 않아 Space의 기존 재화/강화가 남는다.
- `Generator` 원본 `g.doReset`은 `layerDataReset`과 별개로 `power=0`을 직접 대입한다. 단독 함수 테스트에서만 알 수 있었던 효과가 이번 연쇄 실행에서도 관측됐다.
- 동일 보존 효과로 보이는 업그레이드도 **어느 행·어느 주체가 리셋했는지**에 따라 최종 보존 범위가 달라진다. 비용·프레스티지 보상만으로 리셋 회복 시간을 계산하는 모델은 이 원본 경로를 누락해서는 안 된다.

## 증거 단계와 한계

이는 이전의 `layerDataReset` 스파이 호출보다 높은 **초기 8계층의 여러 원본 함수 통합 상태 전이(E3 범위의 부분 증거)**다. 다만 고정 소스의 계층 중 8개만 레지스트리에 등록했으며, 원본 `doReset(layer,force)`의 진입 조건·보상 지급, 모든 계층 `ROW_LAYERS`, UI, 자동화, 실제 저장·로드, 오프라인 진행을 실행하지 않았다.

따라서 **이 테스트만으로 정상 첫 프레스티지 시각, 리셋 회복 시간, M3 모델 완성 또는 전체 28계층 리셋 시스템 인증을 주장할 수 없다.** 다음 작업은 원본 `doReset` 전체 진입 조건과 초기 point 생산 및 첫 2회 프레스티지 연속 시간축을 결합해야 한다.

기존 6게임 정규화 2,551개·대표 공식47개, [7구간 33정책 레지스트리](../growth-models/segment-registry.json)는 이 테스트의 추가만으로 증가하거나 자동 밸런스 적격으로 승격되지 않는다.
