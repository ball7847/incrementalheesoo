# DodecaDragons 신규 플레이어 원본 1200게임초 Miner 정책 연장 실험

## 실행 목적 및 고정 경계

기존 [공식 원본 600초 실험](dd-fresh-native-gold-miner-dragon-600s-20261214.md)에서 검증한 세 정책 `miner-one`, `miner-buy-max`, `miner-reinvest`를, **같은 원본 고정 소스 및 초기 상태**로 새 Chromium 브라우저 세션에서 각각 1200 게임초 재실행한다. [실험 스크립트](../games/dd/fresh-miner-dragon-1200s-browser.cjs) · [원본 재생 CI](../.github/workflows/dd-fresh-miner-1200s.yml).

- 공식 DodecaDragons GitHub SHA `0ed545495bc779077a41832b24b164e6d85eeaa1`, 첫 페이지 22개 파일 해시 확인. 기록된 공개 배포 SHA 2개 불일치 예외는 그대로 엄격히 검사.
- Gold0/Miner0/Dragon 미해금인 **새 원본 초기 상태**, 자원·잠금·구매량 임의 주입 없음.
- 원본 `updateSmall` 150ms와 `updateLarge` 500ms, 가상 50ms scheduler. 원본 Gold 클릭 HTML onclick 1게임초당 1회, Miner와 Dragon 실제 DOM onclick 호출.
- 세 정책 × 1,200게임초 = **최대 3,600개의 1초 체크포인트**가 검증 성공 시 생성된다. 실제 생성 전에는 달성했다고 주장하지 않는다.
- **원본 동결 600초 결과를 필수 회귀 기준으로 사용**한다. 신규 각 정책의 첫 600초 체크포인트/Dragon·Miner 타이밍이 이미 동결된 수치에서 벗어나면 CI 실패.
- 신규 1200초 데이터는 성공한 Actions의 원본 실행 JSON 아티팩트로 보존하고, 결과가 확인될 때만 별도 수치 요약을 확정한다.

## 사전 정의한 분석 질문

1. 600초 종료 시 Gold 잔액이 상대적으로 높았던 개별 구매 정책이 1,200초에도 더 높은지.
2. 일괄 구매의 0개 구매 시도가 600초 이후에도 발생하는지.
3. Dragon 해금 시점이 빠른 광부 1명 정책이 후반 Gold 잔액에서 상대적으로 얼마나 불리해지는지.
4. 600초와 1,200초의 Gold/s 및 Gold 잔액 변화가 단순 선형 성장인지 아닌지.

실제 수치와 우열은 원본 CI 실행 전 **확정하지 않는다**. 실험은 M2 원본 브라우저 정책 경로이며, 실제 사람 시간·UI 접근성·저장·오프라인·후기 해금/자동 밸런싱 적격은 입증하지 않는다.
