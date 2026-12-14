# DodecaDragons 3600게임초 원본 Gold/Miner 재투자 — 사전 등록

[재생 코드](../games/dd/fresh-miner-reinvest-3600s-browser.cjs) · [원본 Chromium CI](../.github/workflows/dd-fresh-miner-reinvest-3600s.yml).

공식 DodecaDragons 고정 GitHub 커밋 `0ed545495bc779077a41832b24b164e6d85eeaa1`의 첫 페이지 22개 원본 SHA-256을 다시 검사한다. 공개 배포와의 기존 두 파일 불일치는 예외를 그대로 명시하고 추가 불일치는 허용하지 않는다. 새 플레이어 Gold0/Miner0/Dragon 미해금에서 게임 경제 원본 `updateSmall`(150ms)·`updateLarge`(500ms)를 가상 50ms 틱으로 3600게임초 실행한다.

실험은 **초당 1번 Gold 버튼을 원본 HTML onclick으로 클릭 + Gold로 살 수 있는 Miner를 개별 구매 + 첫 Dragon 해금 시 원본 버튼 클릭** 정책 하나다. 자원·업그레이드·해금·저장 게임 상태를 임의로 주입하지 않는다. 비경제적 렌더/자동저장은 제외한다.

첫 600초는 [기존 동결 600초](../games/dd/fresh-miner-dragon-600s-summary.json), 첫 1200초는 [기존 동결 1200초의 개별 재투자 정책](../games/dd/fresh-miner-dragon-1200s-summary.json)과 60초 체크포인트·구매 시각/자원 상태를 엄격히 대조한다. 이 게이트를 통과해야 3600초 실험 결과를 인정한다.

### 관측하고자 하는 질문

- Gold 보유량, Gold/s, 광부 수가 3600초까지 어떻게 변하는가?
- 수동 Gold 3600회와 개별 Miner 재투자의 초기 1200초 이후 성장 추세는 어떠한가?
- 원본 Gold 200만·2000만 등 기준이 3600초 내 실제로 관측되는가? 미관측이면 구간 종료를 기록하고 임의 도달 시간을 만들지 않는다.
- 다른 투자정책에 대한 비교 없이 **이 한 정책만의 실제 성장 경로**로 보존한다.

성공 시 3600개의 원본 1초 체크포인트가 Actions 아티팩트에 생성되며 120초 간격 결과를 로그에서 출력한다. 실제 관측이 되기 전에는 Gold, 생산량, 다른 단계 해금 시각을 단정하지 않는다.

증거 수준은 M2 원본 Chromium 고정 정책 구간이며, 실제 사람 플레이·공개 배포본 완전 동일성·저장·오프라인·자동 밸런싱·E4/M3 추가 인증은 포함하지 않는다.
