# DodecaDragons 원본 투자 중단 시점 민감도 — 3,600게임초

[실험 코드](../games/dd/fresh-cutoff-sweep-3600s-browser.cjs) · [원본 CI](../.github/workflows/dd-fresh-cutoff-sweep-3600s.yml).

공식 고정 GitHub DodecaDragons SHA `0ed545495bc779077a41832b24b164e6d85eeaa1`, 첫 페이지 원본22 SHA-256 및 배포 차이 2개 기록을 강제 검증한다. 원본 Chromium 신규 Gold0·Miner0·Dragon 미해금 초기 상태에서 가상 50ms 원본 `updateSmall` 150ms, `updateLarge` 500ms를 3600게임초 실행한다. 세 정책 모두 Gold 버튼은 원본 DOM으로 매 게임초 1번 클릭하며 첫 Dragon 해금도 원본 UI로 실행한다.

- **cutoff600**: 첫 600초까지만 개별 Miner 구매, 이후 3000초 동안 보유 Gold 저축.
- **cutoff1800**: 첫 1800초까지 개별 Miner 구매, 이후 1800초 저축.
- **cutoff2400**: 첫 2400초까지 개별 Miner 구매, 이후 1200초 저축.

세 정책 모두 첫 **600초 동결 원본** [기준선](../games/dd/fresh-miner-dragon-600s-summary.json)을 검사하고 cutoff1800/2400은 첫 **1200초 동결 원본** [기준선](../games/dd/fresh-miner-dragon-1200s-summary.json)까지 비교한다. 원본 재화·기술·초기화 효과를 임의 주입하지 않는다.

계획 목표는 각 정책의 3600초 Gold 잔액·Gold/s·광부 수·Fire와, 투자 중단 시점에 따른 정책 결과의 차이를 **관측치**로 기록하는 것이다. 이후 cutoff1200 및 계속 투자 정책과 동일 종료 시간 기준으로 연결하되 모든 중단 시점의 최적화를 주장하지 않는다.

최초 실제 CI가 끝나기 전에는 3600초의 수치를 확정하지 않는다. 기존 M2 수준·고정 소스 배포 SHA 불일치 한계·사람 플레이 시간 미검증·자동 밸런싱 적격0·인증 M3 2개는 유지한다.
