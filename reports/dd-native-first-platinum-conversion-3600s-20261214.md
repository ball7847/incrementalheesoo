# DodecaDragons 원본 Alchemy → Platinum 전환·첫 업그레이드 실험

[실행 스크립트](../games/dd/fresh-platinum-3600s-browser.cjs) · [원본 Chromium CI](../.github/workflows/dd-fresh-platinum-3600s.yml).

공식 고정 소스 `0ed545495bc779077a41832b24b164e6d85eeaa1` 원본 22파일 SHA-256 재검증과 공개 배포 SHA 차이 2건을 유지한다. 신선한 Gold0/Miner0에서 원본 150ms/500ms 경제 콜백 및 초당 Gold 실제 HTML 클릭을 3,600게임초 재생한다. 두 정책은 [기존 Fire→Alchemy 원본 관측](../games/dd/fresh-fire-alchemy-3600s-summary.json)의 첫 **2,760 게임초 120초 체크포인트 23개**를 재현한 뒤에만 분기한다.

- `no-platinum-convert`: Alchemy 이후에도 기존 Fire 업그레이드 정책 유지, Platinum 전환 버튼은 클릭하지 않는다. 최종 3,600초까지 전경 상태는 이전 동결 원본과 일치해야 한다.
- `convert-platinum-every30`: Alchemy 원본 해금 이후 첫 **2,820 게임초**부터 30게임초마다 원본 `platinumConvert()` HTML 버튼을 클릭한다. Cooldown이 0이고 Platinum 예상 수령량이 양수일 때만 전환한다. Platinum이 200 이상이면 원본 `buyPlatinumUpgrade(1)` 버튼으로 Gold/s +20% 업그레이드 구매를 시도한다.

원본 `scripts/alchemy.js`는 `platinumConvert()` 성공 시 Gold를 0으로 초기화하고, 쿨다운 3을 적용한다. `buyPlatinumUpgrade(1)`은 Platinum 200을 소모하고 업그레이드 구매 횟수를 1회 증가시키는 원본 처리다. 직접 Platinum이나 Gold를 주입하지 않으며 구매·전환이 실패하면 검증도 실패하도록 한다.

## 측정 질문

첫 Platinum 전환 시각, 실제 전환 성공 횟수, Platinum 획득량, 첫 Platinum 업그레이드 구매 및 Gold 잔액·Gold/s 차이를 비교한다. 원본 CI가 완료되기 전에는 해당 사건이 관측됐다고 단정하지 않는다.

이 실험은 Alchemy를 이미 실제 원본에서 해금한 **M2 고정 정책 구간**의 연장이다. 조작 스크립트의 30초 전환 주기와 실제 사용자 행동은 다르며, 저장·오프라인·전체 경제 최적화·본 게임 개발 시 자동 밸런싱 적용을 인증하지 않는다.
