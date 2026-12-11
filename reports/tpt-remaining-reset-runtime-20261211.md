# Prestige Tree Rewritten: 나머지 13개 doReset 직접 실행 936건

## 검증과 모집단

고정 원본 [layers.js](https://jacorb90.me/Prestige-Tree/js/layers.js), SHA-256 `4dcf86048b79881113ff3ccef01d14c2a34876d10a19eb57a669b5ebd8445f04`의 모든 계층 `addLayer` 정의에서 `doReset()`이 존재하는 **28개 메서드**를 확인했다.

이전 [5개 1,040개 직접 호출](tpt-reset-retention-matrix-20261210.md)과 [10개 추가 630개 직접 호출](tpt-other-reset-callbacks-20261211.md)에 이어 **나머지 13개 메서드** (`g,h,q,o,ba,ps,n,hs,i,ge,en,r,ai`)의 원본 함수 자체를 VM에서 실행했다.

- 각 13개 메서드 × **12개 리셋 주체** × **6개 마일스톤·강화 조건** = **936회**.
- 실제 원본 Decimal을 사용하고 `player` 상태를 독립 주입했다. `layerDataReset(layer, keep)`는 호출 여부·목록을 기록하는 **스파이**이며 실제 저장 필드를 초기화하지 않는다.
- 각 메서드의 실행 전·후 확인한 직접 상태 필드도 저장했다. [936개 원본 실행 JSON](../games/tpt/remaining-reset-callbacks-samples.json) · [원본 재현](../games/tpt/remaining-reset-callbacks-probe.cjs) `--check`.

## 원본 콜백별 결과

| 대상 계층 | 직접 호출 | layerDataReset 호출 | layerDataReset 없이 확인된 상태변화 |
|---|---:|---:|---:|
| g | 72 | 66 | 6 |
| h | 72 | 48 | 24 |
| q | 72 | 48 | 24 |
| o | 72 | 48 | 24 |
| ba | 72 | 36 | 24 |
| ps | 72 | 36 | 36 |
| n | 72 | 18 | 36 |
| hs | 72 | 18 | 0 |
| i | 72 | 18 | 0 |
| ge | 72 | 0 | 18 |
| en | 72 | 36 | 6 |
| r | 72 | 6 | 30 |
| ai | 72 | 0 | 18 |
| **합계** | **936** | **378** | **246** |

`layerDataReset` 없이 확인한 상태변화는 **관측 필드에서 전후가 다른 경우**만 세었다. `resetter`가 다른 행이어도 원본 함수 자체가 먼저 다른 필드를 바꾸는 경우를 포함하며, 게임 전체 상태변화 수가 아니다.

## 밸런싱에 중요한 경계

1. **원본 콜백 직접 쓰기의 비행(非行) 조건:** `g.doReset`은 `player.g.power`를 먼저 0으로 바꾸고, `h/q/o`는 `player.q.time`과 `energy`를 0으로 만든다. `layerDataReset`이 호출되지 않는 상황에서도 이런 직접 상태 수정이 발생했다.
2. **ba 양/음 밸런스 유지:** ba 마일스톤4와 `player.ba.keepPosNeg=true`를 함께 주입하면 `pos=19, neg=23`이 유지되고, 조건이 없으면 두 값이 0으로 초기화됐다.
3. **ps 보유 Ghost 보존:** `ps.buyables[21]=7`을 주입할 때 리셋 주체의 행이 `this.row+1` 이하이면 복구값 7을 유지하지만, `ma` 같은 row6 리셋에서는 0으로 만드는 분기를 직접 검증했다. 실제 `layerDataReset` 내부 초기화는 이 시험에서 생략했으므로 완전 저장 보존을 주장하지 않는다.
4. **n 먼지 세 종류:** hn 업그레이드53이 없으면 `purpleDust`, `blueDust`, `orangeDust`가 0으로 변경되지만, 해당 업그레이드 보유 조건에서는 주입값을 유지했다.
5. **ge와 ai의 동일 행 효과:** `ge.doReset`은 자기 행(row6) 이상의 리셋 주체에서 기어 관련 필드를 초기화하고, `ai.doReset`은 같은 행(row6)에서 `time`과 `consc`를 초기화한다. 여기서는 더 높은 행 계층을 검사하지 않아 `layerDataReset` 호출이 0이어도 직접 필드 변경이 있었다.
6. **en 대상 순환:** `en.doReset('en')`은 `target=3`을 기본 조건에서 1로, 마일스톤 en3 주입 상태에서 4로 바꿨다.
7. **r 특수 행 조건:** `r.doReset`은 row5·6 주체에서 여러 미니봇 관련 필드를 초기화하지만, `layerDataReset` 호출 기준은 일반적인 row 증가식이 아닌 **row > this.row+1 또는 주체 ai**다. 테스트한 resetter `ai`에서 실제 `layerDataReset` 호출을 확인했다.

## 전체 TPT reset 직접 호출 범위

| 소스 범위 | 메서드 | 직접 호출 수 |
|---|---:|---:|
| 기존 p/t/e/s/m | 5 | 1,040 |
| b/sb/sg/ss/hn/ma/mc/ne/id/c | 10 | 630 |
| 이번 g/h/q/o/ba/ps/n/hs/i/ge/en/r/ai | 13 | 936 |
| **합계** | **28개** | **2,606회** |

따라서 **고정 소스에 직접 선언된 28개 doReset 메서드 전부를 적어도 하나 이상의 주입 상태에서 직접 실행**했다. 그러나 `doReset` 메서드에 대한 호출과 게임 엔진 전체 `rowReset`·`completeChallenge`·`layerDataReset`·저장 호환성의 종단 실행은 전혀 다른 증거 단계다.

원본 메서드를 추출하여 직접 실행했으며, 부수효과 스파이를 제외한 상태 변경은 원본 본문 실행 결과다. 정상 플레이로 주입 상태에 도달할 수 있는지, 이벤트 순서나 모든 예외 경로, 실제 리셋 최종 세이브를 재현했는지는 확인되지 않았다. **게임 전체의 reset 시스템을 100% 검증했다는 표현은 금지한다.**

기존 정규화 2,551개·대표 수식 47개 및 전체 전수 완료율 미확정 상태는 유지한다.
