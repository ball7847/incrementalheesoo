# Prestige Tree Rewritten 1.3.1: 콜백·조건 참조 AST 마이닝

고정 소스: [Prestige Tree 공식 레이어 선언](https://jacorb90.me/Prestige-Tree/js/layers.js) · `sources/deployment-evidence.json`의 배포 SHA-256. `node --expose-internals games/tpt/callback-dependency-probe.cjs --check`는 [원본 AST 추출 결과](../games/tpt/callback-dependency-samples.json)와 전체 항목을 엄격 비교한다. 실행 엔진을 거치지 않는 **정적 AST 분석**이다.

## 관측 범위

| 계층/콜백 위치 | 함수 선언 수 |
|---|---:|
| 최상위 layer 등록 정의 | 518 |
| upgrades | 602 |
| milestones | 125 |
| buyables | 486 |
| challenges | 46 |
| bars | 4 |
| clickables | 235 |
| achievements | 100 |
| **합계** | **2,116** |

- 별도의 `addLayer` 등록은 **31개**다. 해당 선언 안에 들어 있는 함수/메서드 표현식 2,116개를 조사했다. 인게임에 독립적으로 등장하는 콘텐츠 2,116개라는 뜻이 아니다.
- 특정 조건·효과·리셋을 참조하는 헬퍼 호출을 정적 식별한 항목은 **1,165건**이며, 중첩 함수·반복 참조/분기까지 포함할 수 있다. 독립 해금 게이트나 실제 런타임 호출 횟수와 동일하지 않다.
- 콜백에서 한 번 이상 참조된 호출명 기준(이름별 콜백 수): `hasUpgrade` **263개**, `hasMilestone` **256개**, `hasAchievement` **120개**다. 이 숫자들은 해당 함수가 런타임에서 참인 상태를 경험했거나 특정 내용을 지급했다는 의미가 아니다.
- `player.*`, `tmp.*`, `layers.*`의 최상위 직접 상태 참조 이름도 콜백별로 수집해 후속 테스트 환경을 준비할 수 있다.

## 데이터 형식 및 활용

각 레코드에는 `layer`, `section`, `entry_id`, `field`, 배포 소스 파일·시작/끝 줄·SHA-256, `direct_function_calls`, `source_level_reference_calls`, `direct_state_roots`를 기록했다. 코드 전체를 별도 저장하지 않고 원본 파일에 대한 위치와 의존성 단서만 남겼다.

이 표는 다음과 같은 실험을 선택하는 데 쓴다.

1. `layerShown`, `unlocked`, `canAfford`가 있는 콜백에서 실제 소유·연구 상태를 만들어 원본 결과 비교.
2. `doReset`, `onPrestige`, `onPurchase`가 있는 콜백에서 초기화·보존·재화 차감을 실행 검증.
3. `gainMult`, `gainExp`, `effect` 등의 콜백에서 관련 `hasUpgrade`·`hasMilestone` 등 조건을 토글해 숫자 효과의 분기, 순서와 수치 경계를 실험.
4. 실험이 끝난 항목만 스키마의 검증 필드에 연결하며, 본 AST 레코드만으로 `numeric_simulation_ready`를 true로 바꾸지 않음.

## 해석 제한

이 수집기는 `addLayer` 최상위 객체와 열거한 하위 sections의 **직접 함수 표현식**을 대상으로 한다. 다른 파일에서 나중에 덮어쓴 정의·계산된 프로퍼티·동적으로 추가된 레이어, 배열/중첩 객체 안에 숨어 있는 모든 콜백의 전수성을 주장하지 않는다. 또한 콜백 내부에서 정의된 중첩 함수의 호출은 상위 함수 AST 부분트리에도 들어갈 수 있으므로 `direct_function_calls`는 단순한 제어 흐름 그래프가 아니다. 헬퍼 호출의 첫 인수에 리터럴이 없으면 실제 참조 대상은 알 수 없다.

이번 작업은 531개 기존 정적 콘텐츠 후보를 다시 2,116개로 바꾸지 않는다. 6개 게임 정규화 2,551개, 대표 수식 47개, 콘텐츠 전수 완료율 미확정 상태를 유지한다.
