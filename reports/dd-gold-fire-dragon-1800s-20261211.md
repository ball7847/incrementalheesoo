# DodecaDragons Gold–Fire–Dragon 초기 30분 생산·구매 8정책 비교

원본: [공식 gold.js](https://demonin.com/games/dodecaDragons/scripts/gold.js) · [fire.js](https://demonin.com/games/dodecaDragons/scripts/fire.js) · [dragon.js](https://demonin.com/games/dodecaDragons/scripts/dragon.js) · [script.js](https://demonin.com/games/dodecaDragons/scripts/script.js) · [constants.js](https://demonin.com/games/dodecaDragons/scripts/constants.js). 출처의 배포 SHA-256을 각 파일별로 고정한다. [8정책 원본 실행 관측](../games/dd/gold-fire-dragon-policy-samples.json) · [재실행](../games/dd/gold-fire-dragon-policy-probe.cjs).

## 모델 경계

초기 Gold 0·Fire 0·Miner 0·Dragon Stage 1, 1클릭 Gold 1, Fire 강화 구매 0, 다른 진척 없음. **모델 자체에서 150ms마다 원본 초기 기본 Gold/s·Fire/s 식을 재평가**, 500ms마다 원본 `goldPerSecond/timeDivider`와 `firePerSecond/timeDivider` 적립식을 적용(`timeDivider=2`), 1초마다 원본 `produceGold()`를 호출한다. 500ms마다 순서대로 Dragon 최초 해금 Gold200 → Fire 탭 해금 Gold5000 → 조건부 성체 Dragon Gold250만 → 조건부 Fire 강화1 → 원본 광부 개별 1회 또는 일괄 구매 1회.

구매 정책 **광부 single/bulk × Fire 강화 1 구매 활성/비활성 × 성체 Dragon 구매 활성/비활성 = 8개**, 각 **1800초**. 30초 간격 체크포인트 60개씩 **총 480개**를 고정했다.

**주의:** 원본 공식 중 조건이 무효인 초기 구간의 기본식만 사용했다. 브라우저 전체 `updateSmall`, 전체 `updateLarge`, 자동화, 콘텐츠 해금 다른 보정식과 상호작용, 실시간 비동기 콜백, 저장·재개는 재현하지 않았다. 특히 초기 Gold 원본 식의 Fire 보정, 초기 Fire1 생산식, 성체 Dragon×100 생산 보정만 고정 사용했으며 게임 UI가 실제로 명령을 호출하는 시간·순서는 **실험 설계**다.

## 8개 정책의 핵심 관측

| 광부 | Fire 강화1 구매 | Dragon 최초 해금 | Fire 탭 해금 | Miner 50개 | 1800초 Miner | Fire 강화1 Lv | Fire/s | 잔여 Gold |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| single | 비활성 | 164초 | 501초 | 350.5초 | 82 | 0 | 1 | 26,927.217 |
| single | 활성 | 164초 | 501초 | 350.5초 | 82 | 8 | 11.175 | 16,288.335 |
| bulk | 비활성 | 173초 | 508초 | 357초 | 82 | 0 | 1 | 23,532.470 |
| bulk | 활성 | 173초 | 508초 | 357초 | 82 | 8 | 11.175 | 12,409.160 |

`adultDragon` 활성·비활성은 두 가지 광부 정책, 두 가지 Fire 정책에서 각각 같은 숫자를 보였다. **8개 정책의 어느 경우에도 Gold 250만 요구를 충족하지 못해 성체 Dragon 구매 함수가 실행되지 않았기 때문**이다. 실험에 실제 성체 Dragon 효과가 관측됐다고 해석해서는 안 된다.

Fire 강화1 구매 활성 때 1800초 Fire 생산은 `2^(8^0.6) ≈ 11.175/s`, 미구매 상태는 `2^(0^0.6) = 1/s`. **초당 생산 증가가 Gold 잔여액 증가를 보장하지 않는다.** 이 실험에서는 같은 Miner 82개여도 Fire 강화 활성 정책의 잔여 Gold가 더 낮았다. 다만 Fire 잔액과 Gold/s 등 다른 지표도 함께 비교해야 한다.

## 주요 실험 수치

| 비교 | single | bulk |
|---|---:|---:|
| Dragon 최초 해금 | 164초 | 173초 |
| Fire 탭 해금 | 501초 | 508초 |
| 10 Miner 최초 | 76초 | 77초 |
| 50 Miner 최초 | 350.5초 | 357초 |
| Fire 강화 1 최초 구매 | 501초 | 508초 |
| 1800초 Miner | 82 | 82 |

이번 주어진 초기 조건과 구매·우선순위에선 single이 Dragon을 9초, Fire 탭을 7초 먼저 해금했다. 이는 **이 모델에서 관측한 시간 차이**이지 실제 유저 평균·공식 권장 빌드·전체 게임의 최적 전략은 아니다.

## 후속

1. Gold 보유액 250만 도달 이후를 보기 위한 **성체 Dragon 구매 목표에 따라 광부 구매를 중단하고 저축하는 별도 정책**을 모델링한다.
2. 실제 Fire 탭 초기 해금 이후 `fireUpgrade2/4/5` 등 금 생산 보정과 강제 구매·자동 구매까지 원본 식으로 연결한다.
3. 업그레이드의 정상 선행 조건, 업적 및 UI 버튼 노출, 초기 클릭당 Gold와 오프라인·저장 경로가 결합된 종단 시뮬레이션은 별도의 검증으로 수행한다.

전체 정규화 2,551개·대표 수식 47개 및 콘텐츠 총량 미확정 상태를 보존한다.
