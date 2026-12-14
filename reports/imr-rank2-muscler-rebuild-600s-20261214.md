# IMR 원본 Rank2 이후 Muscler 재건: 600게임초 정책 실험

## 소스·경로

공식 Incremental Mass Rewritten GitHub 고정 SHA `be018c7d0864c3a9710724ee287075b9a479a822`의 원본 46파일 SHA-256을 검증한다. 원본 20Hz 경제 루프 및 실제 HTML `ranks_0`·`building_btn_mass_1`의 `onclick`을 이용한다. 최초 신규 게임 Mass0·Rank0·Muscler0에서 시작한다.

[실험 코드](../games/imr/rank2-reinvest-600s-browser.cjs) · [전용 원본 CI](../.github/workflows/imr-rank2-reinvest-600s.yml). 처음 100초 및 180초까지 원본 기존 [100초](../games/imr/rank-muscler-dom-100s-summary.json)·[180초](../games/imr/second-rank-180s-summary.json) 정책 결과가 일치해야 진행된다.

## 600초 정책

| 정책 | 초기 Rank1 후 Muscler | Rank2 구매 | 180초 이후 행동 |
|---|---|---|---|
| rank3-hold | 3개 | 미구매 | 구매 없이 관측 |
| rank3-buy | 3개 | 100.05초 원본 DOM | Muscler 3개까지 다시 구매 |
| rank5-hold | 5개 | 미구매 | 구매 없이 관측 |
| rank5-buy | 5개 | 100.05초 원본 DOM | Muscler 5개까지 다시 구매 |

Rank2를 구매하는 두 정책은 기존 180초 고정 원본과 동일한 Rank2/Muscler0/초기화 상태에서 출발해 180초 **이후** 다시 원본 HTML로 Muscler를 구매한다. 상대 정책은 Rank1 및 기존 Muscler를 유지한다. 신규 재화나 임의 상태는 주입하지 않는다.

## 실제 측정 질문

- Rank2 리셋 후 Muscler 재구매를 최초 실행할 수 있는 게임 시각과 이후 Mass/s, 600초 Gold가 아닌 **Mass 잔액**.
- Rank2가 높은 잠재 생산력에 보탬이 되어 600초 내 Rank1 유지 정책을 잔액 측면에서 추월하는지. 추월이 없으면 그 사실만 보고하고, 최적 투자 시각을 추정하지 않는다.
- Rank2 이후 재투자 시각과 잔액·생산량 차이를 별도 지표로 관측한다.

초기 180초에 구매한 Muscler 수는 리셋 후 초기화되므로 누적 클릭 횟수와 현재 보유량을 반드시 구별한다. 이번 실험은 M2 범위의 원본 Chromium·가상 게임 시간·고정 정책 비교다. 저장/오프라인, 정상 인간 플레이 시간, 전역 최적화, E4/M3 자동 승격, 자동 밸런싱 수치 확정은 포함하지 않는다.
