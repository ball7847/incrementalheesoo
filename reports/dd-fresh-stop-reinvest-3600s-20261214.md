# DodecaDragons 원본 3,600게임초: 광부 투자를 1,200초에 중단하고 Gold 저축

[실행 코드](../games/dd/fresh-stop-reinvest-3600s-browser.cjs) · [전용 원본 CI](../.github/workflows/dd-fresh-stop-reinvest-3600s.yml)

공식 고정 DodecaDragons GitHub 커밋 `0ed545495bc779077a41832b24b164e6d85eeaa1`의 첫 페이지 소스 22개 SHA를 확인하고, 기존 배포와 다른 2개 파일은 예외로만 허용한다. 원본 Chromium 새 게임 Gold0/Miner0/Dragon 미해금에서 가상 50ms 틱으로 원본 `updateSmall` 150ms·`updateLarge` 500ms 함수를 실행한다. Gold 버튼은 3,600게임초 동안 매 초 1번 누른다.

**고정 정책**: 0~1,200초에는 원본 Miner 개별 구매와 첫 Dragon 해금을 기존 `miner-reinvest` 정책과 동일하게 진행한다. 1,200초 이후에는 더 이상 광부를 구매하지 않고 Gold를 저축한다. Dragon 구매 등 기존 1,200초 경로는 그대로다. 처음 600초/1,200초의 동결 원본 골드·생산량·광부 수·Fire와 해금 시각을 [600초](../games/dd/fresh-miner-dragon-600s-summary.json) 및 [1,200초](../games/dd/fresh-miner-dragon-1200s-summary.json) 자료에 대해 재검증한다.

## 측정 질문

- 일정한 투자 종료 시점이 있을 때 3,600초 Gold 잔액이 계속 재투자하는 경로와 얼마나 달라지는가?
- 1,200초 보유 광부75명과 생산량이 원본 경제 루프를 통해 이후 어떤 성장세를 보이는가?
- 3,600초 보유 Gold를 시간/목표 경험의 대체 지표로 잘못 해석하지 않고, Gold/s·Fire·행동 횟수도 함께 기록한다.

**실제 원본 CI가 실행되기 전에는 3,600초 수치와 정책 우위를 확정하지 않는다.** 이후 다른 투자 중단 시점, Alchemy/Platinum, 저장·오프라인, 전역 최적성 및 실제 플레이 시간은 검증하지 않는다. M2 제한적 정책 실험이고 자동 밸런싱 적격 0과 E4/M3 인증 2개는 변하지 않는다.
