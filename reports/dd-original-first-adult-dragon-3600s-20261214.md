# DodecaDragons 원본 Dragon 2단계(Adult Dragon) 첫 실제 강화

[원본 Chromium 스크립트](../games/dd/fresh-dragon2-3600s-browser.cjs) · [전용 CI](../.github/workflows/dd-fresh-dragon2-3600s.yml).

고정 공식 원본 SHA `0ed545495bc779077a41832b24b164e6d85eeaa1`의 파일22개를 검사하고 기존 공개 배포와 두 파일이 다른 원본 예외를 유지한다. 모든 정책은 새 게임 Gold0/Miner0에서 첫 600초 원본 Gold/Miner/Dragon 투자 경로를 [동결 관측](../games/dd/fresh-fire-alchemy-3600s-summary.json)에 맞춰 재현한다. 원본 150ms/500ms 타이머와 초당 1회 원본 Gold HTML 클릭을 가상 50ms 경제 틱으로 3600게임초 실행한다. 이후 두 독립 정책으로 비교한다.

- **fire-hold-dragon1**: 첫 Dragon 해금·Fire 업그레이드·Alchemy 해금의 기존 [#108](https://github.com/ball7847/incrementalheesoo/pull/108) 경로를 변형 없이 재생한다. 첫 Dragon 1단계 유지.
- **fire-dragon2**: 동일 경로에서 Gold 2,500,000 이상이고 Fire가 해금되면 원본 `upgradeDragon(1)` HTML 버튼을 실제 클릭한다. `game.dragonStage` 1→2, Gold 정확히 250만 소비를 확인한다. Fire 및 Alchemy 구매 정책은 동일하게 실행하되 리셋·지출 결과에 따라 Alchemy 시점은 달라질 수 있다.

공식 [원본 scripts/dragon.js](https://github.com/DemoninCG/DodecaDragons/blob/0ed545495bc779077a41832b24b164e6d85eeaa1/scripts/dragon.js)에는 첫 성체 Dragon 강화의 Gold 2,500,000 조건과 UI·이미지·단계 변경 처리가 있다. 이 금액은 **원본 소스 정의**이지 새 실험의 관측 가격 도달시각이 아니다.

## 검증 질문

원본 2단계 Dragon의 최초 구매 가능·실행 시각, Gold 지출, 이후 Alchemy 원본 해금시각, 3600초 Gold·Gold/s·Fire·클릭 수와 첫 Dragon1 대조군을 비교한다. 구매 불가능하면 최초 구매시각을 미관측(null)으로 기록한다. 전체 UI 조작 시간, Gold 생산의 전역 최적화, 이후 Dragon3 이상, 자동 밸런스 적격, 새 E4/M3 인증을 주장하지 않는다.
