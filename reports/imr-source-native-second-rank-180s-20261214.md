# Incremental Mass Rewritten — 첫 Rank 이후 두 번째 Rank 선택의 원본 브라우저 마이닝

## 선행 원본 실험의 재현 게이트

공식 IMR 고정 GitHub SHA `be018c7d0864c3a9710724ee287075b9a479a822`의 원본 파일 46개 SHA-256을 재검증한다. 원본 HTML Rank 버튼과 Muscler 버튼의 `onclick`, 원본 20Hz 루프를 사용하여 **신규 게임 초기 상태부터 100게임초**까지 [기존 동결 6정책 실험](../games/imr/rank-muscler-dom-100s-summary.json)의 Rank + Muscler3 / Rank + Muscler5 결과를 각각 재현해야 한다. 임의 재화 및 업그레이드 상태 주입 금지.

그 뒤 100게임초를 넘어 180게임초까지 네 독립 정책을 관측한다.

| 구간 | 정책 | 100초 이후 행동 |
|---|---|---|
| Muscler3 투자 | `rank3-hold` | Rank1 그대로 유지 |
| Muscler3 투자 | `rank3-buy` | 원본 UI에서 Rank2 구매 가능하면 1회 구매 |
| Muscler5 투자 | `rank5-hold` | Rank1 그대로 유지 |
| Muscler5 투자 | `rank5-buy` | 원본 UI에서 Rank2 구매 가능하면 1회 구매 |

[원본 실행 코드](../games/imr/second-rank-180s-browser.cjs) · [전용 CI](../.github/workflows/imr-second-rank-180s.yml). 모두 별도 새 브라우저의 원본 게임 초기 상태를 사용한다. 기준선과 구매 정책은 **100초 지점의 모든 관측 필드가 같아야 한다**.

## 사전 정의한 확인 항목

- Rank2 실제 구매 허용 시각과 `button#ranks_0`의 `.click()` 이벤트 이후 Rank 보유량 증가.
- Rank2 구매 전후 기존 Mass, Muscler, 초당 생산량, 다음 Rank 구매 가능 여부 및 180초 종료 잔액.
- Muscler3과 Muscler5 전략의 Rank2 도달 시간 차이.
- Rank2가 180초 내에 미관측이면 `null`로 기록하며 무한/불가능으로 해석하지 않는다.
- 구매/저축 간 180초 종료 잔액 비교는 동일한 100초 시작 상태를 확인한 쌍에서만 수행한다.

이번 작업은 원본 코드·화면 DOM 이벤트와 고정 정책을 재생하는 M2 제한 실험이다. 시계는 **가상 50ms 원본 틱**이며 실제 사람이 플레이한 시간이 아니다. 저장·오프라인, 장기 Rank/Prestige 전체, 동등한 조작 비용, 모든 투자 정책의 최적성은 검증하지 않는다. E4/M3 인증 2구간과 엄격 자동 밸런싱 적격 0개 유지.
