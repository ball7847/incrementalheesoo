# DodecaDragons 원본 Alchemy → Platinum 전환·첫 업그레이드 실험

[실행 스크립트](../games/dd/fresh-platinum-3600s-browser.cjs) · [원본 Chromium CI](../.github/workflows/dd-fresh-platinum-3600s.yml).

공식 고정 소스 `0ed545495bc779077a41832b24b164e6d85eeaa1` 원본 22파일 SHA-256 재검증과 공개 배포 SHA 차이 2건을 유지한다. 신선한 Gold0/Miner0에서 원본 150ms/500ms 경제 콜백 및 초당 Gold 실제 HTML 클릭을 3,600게임초 재생한다. 세 정책은 [기존 Fire→Alchemy 원본 관측](../games/dd/fresh-fire-alchemy-3600s-summary.json)의 첫 **2,760 게임초 120초 체크포인트 23개**를 재현한 뒤에만 분기한다.

- `no-platinum-convert`: Alchemy 이후 기존 Fire 업그레이드 정책을 유지하며 Platinum 수동 전환 및 Platinum 업그레이드 구매를 모두 하지 않는다. 3,600초 기존 Fire/Alchemy 동결 원본과 일치해야 한다.
- `passive-platinum-upgrade`: Platinum 수동 전환 없이 Alchemy가 자동 생산한 Platinum으로만 업그레이드1을 실제 원본 HTML에서 구매한다.
- `convert-platinum-every30`: Alchemy 원본 해금 이후 첫 **2,820 게임초**부터 30게임초마다 원본 `platinumConvert()` HTML 버튼을 클릭한다. Cooldown이 0이고 Platinum 예상 수령량이 양수일 때만 전환한다. Platinum이 200 이상이면 원본 `buyPlatinumUpgrade(1)` 버튼으로 Gold/s +20% 업그레이드 구매를 시도한다.

원본 `scripts/alchemy.js`는 `platinumConvert()` 성공 시 Gold를 0으로 초기화하고, 쿨다운 3을 적용한다. `buyPlatinumUpgrade(1)`은 Platinum 200을 소모하고 업그레이드 구매 횟수를 1회 증가시키는 원본 처리다. 직접 Platinum이나 Gold를 주입하지 않으며 구매·전환이 실패하면 검증도 실패하도록 한다.

## 측정 질문

첫 Platinum 전환 시각, 실제 전환 성공 횟수, Platinum 획득량, 첫 Platinum 업그레이드 구매 및 Gold 잔액·Gold/s 차이를 비교한다. 원본 CI가 완료되기 전에는 해당 사건이 관측됐다고 단정하지 않는다.

이 실험은 Alchemy를 이미 실제 원본에서 해금한 **M2 고정 정책 구간**의 연장이다. 조작 스크립트의 30초 전환 주기와 실제 사용자 행동은 다르며, 저장·오프라인·전체 경제 최적화·본 게임 개발 시 자동 밸런싱 적용을 인증하지 않는다.

## 공식 원본 Chromium 실행에서 확인한 사건

[최초 원본 Chromium CI](https://github.com/ball7847/incrementalheesoo/actions/runs/49198966708)에서 서로 독립적인 세 정책의 첫 2,760게임초가 기존 Fire/Alchemy 원본 동결과 일치했고, 이후 Platinum의 수동 변환과 업그레이드를 원본 DOM에서 실행했다. [3600초 기계 판독 결과](../games/dd/fresh-platinum-3600s-summary.json)에 3정책×30개, 총 90개 120초 원본 체크포인트를 고정했다.

| 원본 관측 | 수동 전환 없음 | 30초 주기 수동 전환+Platinum 업그레이드 |
|---|---:|---:|
| Alchemy 해금 | 2,719초 | 2,719초 |
| 첫 Platinum 업그레이드1 구매 | 없음 | **2,769초** |
| 최초 수동 Platinum 전환 | 없음 | **2,820초** |
| 성공한 수동 Platinum 전환 | 0회 | 27회 |
| Platinum 업그레이드1 구매 | 0회 | 20회(상한 도달) |
| 3,600초 Platinum 잔액 | **3,524** | 104 |
| 3,600초 Gold | 41,481,307.65 | 0(마지막 전환 직후) |
| 3,600초 Gold/s | 47,152.62 | **267,675.94** |
| 최종 unlocks | 3 | 3 |

### 원본 코드로 확인한 핵심 규칙

[고정 원본 scripts/script.js 2211–2212행](https://github.com/DemoninCG/DodecaDragons/blob/0ed545495bc779077a41832b24b164e6d85eeaa1/scripts/script.js#L2211-L2212)에는 Alchemy가 해금된 경우 각 `updateLarge` 루프마다 `max(bestPlatinumToGet / 20, 2)` Platinum을 추가하는 처리가 있다. 현재 실험의 경제 루프에서는 `updateLarge`가 **500ms마다 실행**되므로 최소 획득량 2 Platinum/루프는 최소 4 Platinum/게임초에 해당한다. Alchemy 해금 이후 881초 동안 수동 전환이 없는 정책에서 Platinum `3,524 = 881 × 4`를 관측한 사실과 일치한다.

따라서 **첫 Platinum 업그레이드1 구매 2,769초는 최초 수동 Platinum 전환 2,820초보다 51게임초 빠르다.** 이를 수동 전환의 결과라고 설명하면 사실과 다르다. Alchemy 자체가 제공하는 소스 원본의 수동 전환 없는 Platinum 획득이 선행 조건이다.

[고정 원본 scripts/alchemy.js](https://github.com/DemoninCG/DodecaDragons/blob/0ed545495bc779077a41832b24b164e6d85eeaa1/scripts/alchemy.js)에 정의된 `platinumConvert()`는 Gold를 0으로 초기화하고 Platinum을 지급한다. 이번 실험은 3,600초에도 버튼을 눌렀으므로 **최종 Gold 0은 생산 실패가 아니라 해당 시각 변환 직후의 잔액**이다. 이 기준으로 두 정책의 Gold 보유량을 직접 비교하여 수익률 우열을 판단하면 오해를 부른다.

수동 Platinum 전환을 포함한 정책의 최종 Gold/s는 대조군보다 높았으나, 그 향상이 여러 번 구입한 Platinum 업그레이드1에 의한 효과 및 다른 Fire 구매 경로 차이가 섞였을 수 있다. **전환 자체의 독립 인과효과를 입증한 실험은 아니다.** 원본 M2 관측, 실제 사람 시간 미검증, 자동 밸런싱 적격0, 범위 제한 E4/M3 2구간은 불변이다.


## 수정·확장한 3정책 통제 실험 (최신 결과)

[후속 원본 Chromium CI #49199524776](https://github.com/ball7847/incrementalheesoo/actions/runs/49199524776)은 원본 소스·초기 상태·2760초 경로를 동일하게 둔 **3개 독립 정책**을 모두 성공시켰다. 원본 실험 아티팩트와 [수정된 90개 원본 스냅샷 JSON](../games/dd/fresh-platinum-3600s-summary.json)에 재화별 상태를 분리했다.

| 3,600게임초 측정 | Platinum 조작 없음 | 자동획득 Platinum으로 Upgrade1만 | 수동 전환 30초 간격 + Upgrade1 |
|---|---:|---:|---:|
| Alchemy 해금 | 2719초 | 2719초 | 2719초 |
| 최초 Upgrade1 | 없음 | **2769초** | **2769초** |
| 최초 수동 Platinum 전환 | 없음 | 없음 | 2820초 |
| 성공한 수동 Platinum 전환 | 0회 | 0회 | 27회 |
| Upgrade1 구매 | 0회 | **17회** | 20회(상한) |
| Platinum 보유량 | 3524 | 124 | 104 |
| 최종 Gold | 41,481,307.65 | **111,315,497.39** | 0 |
| 최종 Gold/s | 47,152.62 | 212,507.92 | **267,675.94** |

**인과 해석 제한:** 자동 획득 Platinum만으로도 Upgrade1이 17회 구매되므로 수동 전환이 생산 증가의 필요조건은 아니다. 수동 전환은 금액의 Gold 초기화와 각종 Fire 업그레이드 경로 차이까지 유발했다. 따라서 수동 전환 여부만 따로 통제한 동일 Upgrade1 구매 횟수 실험이 아니며, 20회와 17회가 낸 차이를 전환 자체의 순수 효과라고 단정하면 안 된다.

첫 Upgrade1 시점 2769초는 첫 수동 전환 2820초보다 **51 게임초 이르다**. 3600초 전환 정책의 Gold0은 마지막 원본 수동 Gold→Platinum 전환 직후 값이며, 생산력 0 또는 무수익을 의미하지 않는다. 모든 수치는 고정 원본 소스의 가상 게임초·기계적 DOM 클릭에 한정된 M2 관측이고 E4/M3/자동 밸런싱 적격으로 승격하지 않는다.
