# DodecaDragons 원본 Dragon 2단계(Adult Dragon) 첫 실제 강화

[원본 Chromium 스크립트](../games/dd/fresh-dragon2-3600s-browser.cjs) · [전용 CI](../.github/workflows/dd-fresh-dragon2-3600s.yml).

고정 공식 원본 SHA `0ed545495bc779077a41832b24b164e6d85eeaa1`의 파일22개를 검사하고 기존 공개 배포와 두 파일이 다른 원본 예외를 유지한다. 모든 정책은 새 게임 Gold0/Miner0에서 첫 600초 원본 Gold/Miner/Dragon 투자 경로를 [동결 관측](../games/dd/fresh-fire-alchemy-3600s-summary.json)에 맞춰 재현한다. 원본 150ms/500ms 타이머와 초당 1회 원본 Gold HTML 클릭을 가상 50ms 경제 틱으로 3600게임초 실행한다. 이후 두 독립 정책으로 비교한다.

- **fire-hold-dragon1**: 첫 Dragon 해금·Fire 업그레이드·Alchemy 해금의 기존 [#108](https://github.com/ball7847/incrementalheesoo/pull/108) 경로를 변형 없이 재생한다. 첫 Dragon 1단계 유지.
- **fire-dragon2**: 동일 경로에서 Gold 2,500,000 이상이고 Fire가 해금되면 원본 `upgradeDragon(1)` HTML 버튼을 실제 클릭한다. `game.dragonStage` 1→2, Gold 정확히 250만 소비를 확인한다. Fire 및 Alchemy 구매 정책은 동일하게 실행하되 리셋·지출 결과에 따라 Alchemy 시점은 달라질 수 있다.

공식 [원본 scripts/dragon.js](https://github.com/DemoninCG/DodecaDragons/blob/0ed545495bc779077a41832b24b164e6d85eeaa1/scripts/dragon.js)에는 첫 성체 Dragon 강화의 Gold 2,500,000 조건과 UI·이미지·단계 변경 처리가 있다. 이 금액은 **원본 소스 정의**이지 새 실험의 관측 가격 도달시각이 아니다.

## 검증 질문

원본 2단계 Dragon의 최초 구매 가능·실행 시각, Gold 지출, 이후 Alchemy 원본 해금시각, 3600초 Gold·Gold/s·Fire·클릭 수와 첫 Dragon1 대조군을 비교한다. 구매 불가능하면 최초 구매시각을 미관측(null)으로 기록한다. 전체 UI 조작 시간, Gold 생산의 전역 최적화, 이후 Dragon3 이상, 자동 밸런스 적격, 새 E4/M3 인증을 주장하지 않는다.


## 공식 원본 Chromium 첫 실행에서 확인한 Dragon2 → Alchemy 경로

[첫 원본 CI](https://github.com/ball7847/incrementalheesoo/actions/runs/49200411322)에서 두 정책의 신선한 게임과 원본 Fire/Alchemy 초기 경로 재현에 성공했다. [3600초 동결 JSON](../games/dd/fresh-dragon2-3600s-summary.json)에 각 정책의 120초 간격 30개 원본 체크포인트를 기록하고, 재생 때 지표와 사건을 직접 대조한다.

| 비교 항목 | Dragon1 유지 | Dragon2 성체 강화 |
|---|---:|---:|
| 첫 Dragon | 165초 | 165초 |
| Fire 업그레이드 해금 | 601초 | 601초 |
| Dragon2 실제 원본 DOM 구매 | 없음 | **1955초** |
| 실제 Alchemy 해금 | 2719초 | **2250초** |
| 3600초 Gold | 41,481,307.65 | **111,736,884.43** |
| 3600초 Gold/s | 47,152.62 | **85,387.54** |
| 3600초 Fire | 33,888.42 | **62,828,149.57** |
| Fire 업그레이드 구매 #1~#5 | 8/8/8/8/7 | 8/8/8/8/8 |

첫 성체 Dragon 강화를 1955게임초에 원본 HTML `upgradeDragon(1)`로 실행하여 Gold 정확히 2,500,000을 소비했고 Dragon Stage가 1→2로 변경됐다. 그 이후 Alchemy는 **469게임초(2719−2250) 더 일찍** 실제 해금되었다.

이 차이에 대한 직접 소스 근거는 [공식 scripts/script.js 1396–1399행](https://github.com/DemoninCG/DodecaDragons/blob/0ed545495bc779077a41832b24b164e6d85eeaa1/scripts/script.js#L1396-L1399)의 `dragonStage == 2`일 때 **Fire/s ×100** 효과다. 원본 결과에서는 Fire가 증가하고 Fire 업그레이드5 구매량도 한 회 더 증가하여 Gold와 Gold/s 개선으로 연결됐다. 다만 **Alchemy 시점 단축의 영향을 단일 효과만으로 완전히 분리한 인과 실험은 아니다**. 구매 비용 지출과 업그레이드 차이가 함께 반영됐다.

이 관측은 오직 3600게임초, 두 고정 정책, 가상 시간 원본 Chromium DOM 실험(M2)에 한정한다. 골드 대비 원리금 회수, 모든 가능한 Dragon 강화 시점, Platinum 이후 경로, 사람 플레이/오프라인 및 전역 최적성은 아직 검증하지 않는다.
