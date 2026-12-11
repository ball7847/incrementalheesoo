# DodecaDragons: Stage2→Stage3 원본 함수 48시간 연속 전이 (2026-12-11)

## 출처 및 실험 범위

[기존 Stage2 이후 16시간·4정책](dd-stage3-16h-native-20261211.md)의 최우선 Fire1 보유·Fire2/4/5 투자 정책을 **같은 원본 고정 JS VM 경로에서 성체 Dragon 이후 48시간까지** 실행했다. [재현 코드](../games/dd/stage3-48h-native-probe.cjs) · [전체 관측 JSON](../games/dd/stage3-48h-native-samples.json).

- 기준: 공식 웹 `web-1.0.0-2026-12-10`의 6개 원본 스크립트 SHA-256.
- 시작 상태: 정상 게임 실행의 자동 저장 복원 **아님**. 기존 4시간 축소 초기 Dragon 도달 모형의 종료 상태를 VM에 주입.
- 원본 로직: `buyFireUpgrade`, `produceGold`, `upgradeDragon(2)`, 원본 Gold·Fire의 근거 스크립트 분기; 50ms 실험 스케줄·150ms 생산율 갱신·500ms 적립.
- 제외: 배포 전체 updateSmall/updateLarge, Alchemy/Platinum, 다른 효과, 저장/오프라인, UI, 브라우저 타이머·실제 사람 구매 행동.
- 검증: 고정 이전 16시간의 모든 **32개 정기 상태·구매 이벤트**를 동일 Decimal 문자열까지 비교. Stage3 도달 초·1회 구매·Gold 차감량을 명시 회귀 테스트로 고정.

따라서 **M2 원본 함수 부분 성장 궤적**이며 M3/자동 밸런스 적격을 주장하지 않는다.

## Stage3 최초 도달 및 실제 구매


| 항목 | 원본 VM 관측 |
|---|---:|
| Stage2 해금 이후 목표 도달 | **119,709초** (33시간 15분 9초) |
| 4시간 이전 축소 경로를 더한 누적 | 134,109초 (37시간 15분 9초) |
| 구매 직전 Gold | 1,000,000,102,911.7148 |
| 원본 `upgradeDragon(2)` 후 Gold | 102,911.71484375 |
| 지불한 Gold | **1조** |
| 전이 후 Dragon Stage | **3** |

지불량은 구매 전·후 Gold의 차이로 확인했으며 버림/정밀도 범위 내에서 1조다. 1조에 도달한 것만 보고 자동으로 Stage3이라고 표기하지 않고 원본 `upgradeDragon(2)`를 실제 호출하여 Stage 값 변화를 확인했다.

## Stage3 전후 성장 상태

| 시점 (Stage2 이후) | Gold | Gold/s | Fire/s | Dragon Stage |
|---|---:|---:|---:|---:|
| 118,800초, 진입 직전 관측 | 약 9,903억 | 약 1,059만 | 약 203.7만 | 2 |
| 120,600초, 진입 뒤 관측 | 약 103.7억 | 약 1,286만 | 약 1억 8,308만 | 3 |
| 172,800초, 48시간 종료 | **약 1조 2,724억** | **약 2,677만** | **약 2억 8,687만** | 3 |

원본 소스의 Dragon Stage2/3 기본 Fire 효과 분기는 각각 ×100과 ×10000이며 비율은 100배다. 위 실험은 Fire 강화 구매·Gold 보유량·캐시 갱신도 바뀌므로 관측된 Fire/s 비율을 오직 Dragon Stage 변화에 의한 인과효과라고 단정하지 않는다.

## 의미와 이후 검증

첫 16시간 실험에서는 1조가 관측되지 않아 Stage3이 단순히 미검증이었다. 이 실험에서 **같은 정책을 더 오래 유지하면** 실제 구매까지 연결됨을 확인했다. 이는 '목표 미도달'과 '구조상 불가능'을 구분해야 한다는 사례다.

다만 성체 Dragon부터 33시간이 실제 플레이의 의도된 밸런스라고 해석해서는 안 된다. 초기 성체 상태는 축소 경로에서 주입됐고, Alchemy/Platinum을 전혀 구매하지 않았으며 원본 전체 시스템을 모방하지 않았다. 정상 게임에서는 해당 콘텐츠가 다른 방식으로 가속될 수 있다.

재현:

```sh
python tools/fetch_evidence.py dd --directory ../work
node --expose-internals games/dd/stage3-long-horizon-probe.cjs --check
node --expose-internals games/dd/stage3-48h-native-probe.cjs --check
```

다음은 (1) 전체 원본 초기 4시간 상태 획득, (2) Alchemy/Platinum 정상 해금 및 투자 정책 비교, (3) 원본 브라우저·전체 tick의 동일 조건 대조, (4) Dragon Stage3 이후 생산/도구해금 및 다음 주요 이벤트를 통합하는 작업이다. 신규 성장 레지스트리/M3 인증은 아직 하지 않는다.
