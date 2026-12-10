# TPT Rewritten 전체 계층 표시 조건 527건 원본 실행 검증

- 고정 원본 [공식 js/layers.js](https://jacorb90.me/Prestige-Tree/js/layers.js), SHA-256 `4dcf86048b79881113ff3ccef01d14c2a34876d10a19eb57a669b5ebd8445f04`.
- 계층 선언 **31개**의 원본 `layerShown()` 메서드 모두를 AST에서 추출하여 **17개 독립 조건 상태**에서 호출했다. **31 × 17 = 527회 Boolean 판정**.
- [완전한 결과 JSON](../games/tpt/all-layer-shown-samples.json) · [원본 재실행](../games/tpt/all-layer-shown-probe.cjs) `--check`.
- 기존 [15개 계층 × 7상태 검증](../games/tpt/layer-shown-runtime-samples.json)과 겹치는 6개 조건에 대해 15개 계층의 동일 결과를 회귀 대조했다.

## 관측값 일부

| 상태 주입 | 표시되는 계층 | 개수 |
|---|---|---:|
| 처음(모두 미해금) | p, a | 2 |
| p만 해금 | p, b, g, a | 4 |
| b만 해금 | p, t, a | 3 |
| p+b+g 해금 | p, b, g, t, e, s, a | 7 |
| p+b+g+t+e+s | p, b, g, t, e, s, sb, q, a, ab | 10 |
| q+ss만 해금 | p, ba, a | 3 |
| 업적 a21만 활성화 | p, a | 2 |
| scShown 플래그만 활성화 | p, a | 2 |
| 업적 a21+scShown 모두 활성화 | p, a, sc | 3 |
| q 해금+q33 강화+선택 활성 | p, sg, a | 3 |
| 31개 해금과 필요 조건 모두 활성화 | 31개 전부 | 31 |

### 핵심 구조

- `a`는 초반 정상 상태부터 표시되므로 이전 15개 조사를 전체 모집단처럼 취급하면 초기 표시 계층을 누락한다.
- `sc`는 `hasAchievement("a",21) && player.scShown`의 **AND** 조건을 갖는다. 조건 한 개만 충족하면 표시되지 않는다.
- `ab`는 `player.t.unlocked || player.s.unlocked`의 **OR** 조건을 갖는다. t 또는 s 하나만 해금된 상태에도 나타난다.
- `sg`는 `(hasUpgrade("q",33)||player.ma.selectionActive)&&player.q.unlocked`로, q 해금이 없는 추가 강화/선택 상태만으로는 표시되지 않는다.
- 시각적 트리 `branches`는 계층 실제 표시·리셋 가능 조건과 동치가 아니다.

## 엄밀한 해석 제한

이 결과는 **함수 호출 자체는 실제 원본**, 다만 **입력은 인위적 분기 상태**다. 정상 플레이에서 b만 해금한 저장이 실제 도달 가능한지, 표시된 레이어에서 `canReset`이 true인지, 리셋으로 재화를 획득했는지 증명하지 않는다. 실험에 포함하지 않은 31개 레이어 외의 동적 레이어·나중에 덮어쓴 정의도 감사 대상이 아니다.

테스트 전체 성공 시 계층 **표시 판정** 527건으로 기록하며 콘텐츠 **527개 발견**으로 기록하지 않는다. 기존 2,551개 정규화 및 대표 수식 47개를 유지한다.
