# DodecaDragons 원본 신규 플레이어 3600초 — 광부 1개와 일괄 구매 비교

[실험 스크립트](../games/dd/fresh-miner-comparison-3600s-browser.cjs) · [전용 CI](../.github/workflows/dd-fresh-miner-comparison-3600s.yml). 공식 DodecaDragons GitHub 버전 `0ed545495bc779077a41832b24b164e6d85eeaa1`의 파일 22개 SHA-256을 검증한다. 기존 배포본과 차이가 있는 2개 파일을 공개하며 추가 소스 불일치는 허용하지 않는다.

신규 Gold0/Miner0/Dragon 미해금에서 원본 Chromium 경제 루프(150ms/500ms)를 50ms 가상 시계로 재생한다. 각 정책은 초당 Gold 채굴 버튼 1회, 원본 HTML onclick으로 Miner 구매·첫 Dragon 해금 명령을 실행한다.

- `miner-one`: 20초에 광부 1명만 구매한 뒤 더 사지 않는다.
- `miner-buy-max`: 구입 가능하면 원본 일괄 구매를 반복한다.

실험의 **첫 600초 및 1200초** 구간은 이미 [600초 동결](../games/dd/fresh-miner-dragon-600s-summary.json) 및 [1200초 동결](../games/dd/fresh-miner-dragon-1200s-summary.json)과 필수 교차 대조한다. 성공할 경우 3600 게임초×2정책, 7200개의 1초 체크포인트를 CI 원본 아티팩트로 업로드한다.

## 사전 정의된 비교

두 정책의 3600초 종료 Gold, Gold/s, Miner 수, Fire, 첫 Dragon 해금, 일괄 구매 호출/실제 구매/0개 구매 횟수를 분석한다. 다른 PR의 개별 재투자 3600초 경로와 동일 소스·클릭 수·관측 시간의 후속 비교에 사용할 수 있지만, 실제 사용자 시간이나 전역 최적성은 주장하지 않는다.

**현재 결과가 아직 성공 CI로 확인되지 않았다면 수치나 정책 우위는 미확정이다.** 이 문서는 원본 M2 제한 실험 계획이며 E4/M3 및 자동 밸런싱 적격 인증을 올리지 않는다.
