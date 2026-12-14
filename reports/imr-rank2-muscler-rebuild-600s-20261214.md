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

## 최초 원본 Chromium 성공 결과

[원본 Actions 실행](https://github.com/ball7847/incrementalheesoo/actions/runs/49196909031)에서 **4개 새 게임 정책**의 20Hz 원본 경제 루프 및 HTML Rank/Muscler 구매 결과를 확인했다. 첫 100초·180초는 기존 동결 원본과 일치했다. [동결 기계 판독 JSON](../games/imr/rank2-reinvest-600s-summary.json)에 사건 시각·100초/180초/600초 보유량을 고정하고 이후 CI가 재현한다.

| 600초 정책 | 최종 Rank | 최종 Muscler | Mass | Mass/s |
|---|---:|---:|---:|---:|
| Muscler3, Rank1 유지 | 1 | 3 | 2,279.50 | 4 |
| Muscler3, Rank2 후 재구매 | 2 | 3 | 1,716.6870 | 4 |
| Muscler5, Rank1 유지 | 1 | 5 | 3,307.8250 | 6 |
| Muscler5, Rank2 후 재구매 | 2 | 5 | 2,488.0743 | 6 |

Rank2는 원본 DOM으로 **100.05게임초에 구매**, 초기화 직후 Muscler0. 재구매는 180.05초부터 실제 원본 DOM으로 시작했다. 두 정책 모두 600초의 Muscler 보유 수를 각각 3개·5개까지 되찾고 최종 Mass/s도 같은 수치가 됐다.

그러나 종료 Mass 잔액 차이는 Muscler3 정책 `2279.5000000001182 − 1716.6870138186382 = 562.81298618148`, Muscler5 정책 `3307.8250000005446 − 2488.074313533705 = 819.7506864668394`이다. 이것은 원본 Rank2 리셋·180초 무투자 구간·이후 Muscler 재구매 정책을 합산한 **단일 시점 잔액 격차**이고 Rank2 투자 전체가 영원히 불리함을 입증하지 않는다. Rank2에서 새로 해금되는 상위 기능과 실제 UI 전체 진행, 이후 구매/프레스티지 및 소비 예산은 범위 밖이다.
