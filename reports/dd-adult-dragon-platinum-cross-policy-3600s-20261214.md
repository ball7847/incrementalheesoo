# DodecaDragons 원본 성체 Dragon2 → Alchemy → Platinum 교차 정책 (3,600게임초)

## 검증 대상과 원본 계약

공식 DodecaDragons 고정 소스 `0ed545495bc779077a41832b24b164e6d85eeaa1`의 22파일 SHA-256을 확인한다(공개 배포와 index.html, scripts/script.js 2건 불일치 유지). 원본 150ms/500ms 게임 경제 콜백과 Gold 초당 1회 실제 HTML 버튼, 원본 광부·Dragon·Fire·Alchemy·Platinum 버튼만 사용한다. 신규 게임 Gold0/Miner0에서 세 독립 정책을 각각 3,600 **가상 게임초** 실행하며 게임 상태 또는 재화를 주입하지 않는다.

[원본 Chromium 실행 코드](../games/dd/fresh-adult-platinum-3600s-browser.cjs) · [전용 CI](../.github/workflows/dd-adult-platinum-3600s.yml). [기존 Dragon2 원본 3,600초 관측](../games/dd/fresh-dragon2-3600s-summary.json)의 첫 **2,280게임초**를 세 정책 모두 재현해야 한다. 첫 성체 Dragon2 구매는 1,955초, Alchemy는 2,250초였으며 새로운 정책은 Alchemy 이후 Platinum부터 분기한다.

| 정책 | Alchemy 이후 Platinum 처리 |
|---|---|
| adult-hold-platinum | 변환/Platinum 업그레이드 구매 없음. 기존 Dragon2 원본의 최종 3,600초 상태까지 일치 필수 |
| adult-passive-upgrade | 원본 Alchemy 수동 전환 없는 Platinum 생산으로 업그레이드1을 구매(최대 20회) |
| adult-convert-upgrade | 위 구매와 함께 2,820초부터 30게임초 간격 원본 수동 Platinum 전환 수행 |

원본 Fire 업그레이드 1~5는 각 최대 8회까지, 초당 원본 UI 구매 1회 조건을 유지한다.

## 답할 질문

성체 Dragon2의 조기 Alchemy 해금과 Platinum 자동 생산·수동 전환·업그레이드의 조합에서 최초 Platinum 업그레이드 시간, 수동 전환 시각, 횟수, 원본 3,600초 Gold/s·Gold/클릭·Platinum/Gold/Fire 잔액은 어떻게 달라지는가? 원본 Dragon1 기반 [Platinum 3정책](../games/dd/fresh-platinum-3600s-summary.json)의 동일한 3,600초와 비교한다.

**분리해서 해석할 것:** 수동 전환은 Gold를 0으로 만들 수 있어 종료 Gold 잔액은 측정 순간에 의존한다. Platinum 기본 자동 획득(Alchemy 원본 gameLoop)은 수동 전환과 독립적이다. Adult Dragon2는 Gold 250만 비용·Fire/s 100배 효과와 더 빠른 Alchemy를 동시에 유발하므로 단일 원인 최적화로 단정하지 않는다.

원본 실행 전 신규 결과는 미확정이다. 원본 Chromium 3독립정책·가상 게임 시간 M2 제한 증거에 한정하며 게임 전체, 정상 플레이 시간, 오프라인 및 E4/M3 추가 인증이나 자동 밸런싱 적격을 주장하지 않는다.

## 원본 Chromium 성공 결과

[원본 전용 CI #49203675629](https://github.com/ball7847/incrementalheesoo/actions/runs/49203675629)가 세 독립 원본 게임 정책에서 Dragon2/Alchemy 이벤트와 2,280초 이전 고정 원본 경로를 재현했다. [세 정책 3,600초 동결 데이터](../games/dd/fresh-adult-platinum-3600s-summary.json)는 **3×30=90개 원본 120초 스냅샷**과 최종 재화·원본 UI 구매 횟수를 저장한다. 새로운 CI가 이를 전량 비교한다.

| 3,600게임초 | Dragon2 이후 무구매 | 자동 Platinum만 강화 | 수동 Platinum 30초 전환 + 강화 |
|---|---:|---:|---:|
| 첫 Dragon2 | 1955초 | 1955초 | 1955초 |
| 첫 Alchemy | 2250초 | 2250초 | 2250초 |
| 첫 Platinum Upgrade1 | 없음 | **2300초** | **2300초** |
| 첫 수동 Platinum 전환 | 없음 | 없음 | 2820초 |
| Platinum Upgrade1 구매 | 0 | **20** | **20** |
| 수동 Platinum 전환 | 0 | 0 | 27 |
| 종료 Gold/s | 85,387.543480 | **427,815.039479** | 424,875.208403 |
| 종료 Gold | 111,736,884.432171 | **387,124,987.376238** | 0 |
| 종료 Platinum | 5,400 | 1,400 | 2,023 |
| 종료 Fire | 62,828,149.568679 | 65,035,634.449524 | 57,929,174.927962 |

중요한 해석: 이 고정 실험에서 **Alchemy의 자동 Platinum 생산만으로 Upgrade1 20회 상한에 도달**한다. 수동 전환 후에도 같은 20회이며, 3,600초의 Gold/s는 오히려 수동 전환 없는 강화 정책이 약 `427815.0394794782 - 424875.2084034525 = 2,939.831076` 높다. 하지만 수동 전환 자체는 Gold0 초기화로 보유 Gold가 달라지고, Gold량이 생산 공식에 영향을 주며, 여러 상품 구매시점도 다르다. 따라서 “수동 전환이 일반적으로 해롭다”가 아닌 **동일 3,600초 정책 종료시점 관측**으로만 해석한다.

Dragon1 원본 [Platinum 3정책](../games/dd/fresh-platinum-3600s-summary.json)에서는 수동 전환 없는 강화 17회였지만 Dragon2 기반에서는 **20회**였다. 더 빠른 Alchemy 해금과 원본 Fire 효과가 포함된 복합 정책 차이이며 두 조건에서 Dragon의 독립 효과만 분리한 것은 아니다.

이것은 원본 HTML 클릭/게임 콜백에서 검증한 M2 범위이며 UI 조작 가능성 전체, 인간 시간, 오프라인, 장기 재투자·전역 최적성, 자동 밸런싱 적격 인증을 포함하지 않는다.
