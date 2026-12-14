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
