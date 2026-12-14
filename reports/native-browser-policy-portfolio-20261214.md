# 원본 Chromium 4게임·16정책 — 목표 달성시간과 종료 재화 분리 인덱스

## 목적과 근거

실제 원본 브라우저로 재생한 Shark Incremental·The Prestige Tree Rewritten·Incremental Mass Rewritten·DodecaDragons 네 게임의 **16개 고정 정책**을 동일한 필드로 조회한다. 사용자 게임의 가격/수익률을 여기서 자동 결정하지 않으며, 게임마다 자원 단위·목표 이벤트·관측 시간은 분리한다.

[기계 판독 포트폴리오](../growth-models/native-browser-policy-portfolio.json) · [원본 JSON에서 재계산](../growth-models/native_browser_policy_portfolio.py) · [검증 테스트](../tests/test_native_browser_policy_portfolio.py).

## 실측값

| 게임 | 정책 수 | 테스트 목표 | 관측상 가장 빠른 정책 | 목표시각·관측 창 |
|---|---:|---|---|---|
| Shark | 2 | 첫 리셋 이후 두 번째 Prestige 가능 | 첫 Shard p1 즉시 구매 | +2,105.7 게임초 (저축 정책은 +3,600초 내 미도달) |
| TPT | 3 | 두 번째 Prestige 실제 원본 Vue 리셋 | p11 즉시 구매 | 10.05 게임초 (2초 지연 구매12.05초, 미구매25초 내 미도달) |
| IMR | 6 | 처음 Rank DOM 구매 | 즉시 Rank 선택 정책들 | 5.10 게임초 (방치는 100초 내 미구매) |
| DodecaDragons | 5 | 첫 Dragon 원본 DOM 해금 | 광부1명만 구매 | 120 게임초 (개별 재투자165초, 일괄 구매166초) |

같은 시간에 모은 최종 재화가 비교 가능한 **게임 내부 정책**으로만 종료 보유액의 상위 정책을 계산한다.

- IMR 100초: Rank+Muscler5 구매 정책 Mass `307.82500000000584` (Rate6 Mass/s), Rank만 구매한 정책 `94.89999999999675`.
- DD 600초: 광부 지속 개별 구매 정책 Gold `6646.092243667511`, 광부1명 정책 `2198.622585280958`. 그러나 Dragon 첫 해금은 반대로 광부1명 정책이 45초 먼저다.
- Shark는 두 번째 리셋 도달과 +3,600초 중도절단으로 **서로 종료시점이 다르다.** 따라서 이번 인덱스에서 최종 Fish 보유액 상위 정책을 계산하지 않는다.
- TPT는 실제 두 번째 Prestige 리셋 후 Points가 0으로 초기화되므로, 최종 Points의 크기로 정책을 비교하지 않는다.

## 증거 등급 및 주의 사항

- Shark 소스 56파일 원본 배포 해시 일치, 두 정책의 첫 Prestige→두 번째 Prestige 상태를 실제 원본 UI로 재생했지만 별도 M3 인증을 마친 것은 아니다(M2).
- TPT 실제 원본 Vue 3정책·47개 원본 함수 참조 체크포인트로 범위 제한 E4/M3 인증 완료. GitHub 고정 원본과 공개 배포판의 `index.html`이 다르므로 고정 버전에 한정.
- IMR 공식 소스 46파일 일치, Rank·Muscler 실제 DOM 클릭 및 20Hz 원본 루프. 원본 함수와 별도의 M3 인증은 완료하지 않았다(M2).
- DD 공식 GitHub 고정 버전 소스22개 중 공개 배포와 일치20개, `index.html` 및 `scripts/script.js`가 충돌. 가상 150/500ms 경제 루프와 원본 버튼 정책만 포함하며 공개 배포 전체 동등성을 주장하지 않는다(M2).

원본 자원 Fish/Points/Mass/Gold를 같은 단위로 비교하거나 목표시간을 실제 사람이 클릭한 시간으로 제시해서는 안 된다. 목표 미도달은 도달불가능이 아니라 관측 창 종료를 의미하므로 `goal_at_seconds=null`로 유지한다. 기존 6게임 레거시14구간·72정책·34비교쌍에 신규 16정책을 중복 합산하지 않는다. 전체 자동 밸런싱 적격 `0`을 유지한다.

## 검증 명령

```bash
python growth-models/native_browser_policy_portfolio.py --check
python growth-models/native_browser_policy_portfolio.py --check --game dd
python -m unittest discover -s tests -p 'test_native_browser_policy_portfolio.py' -v
```

`--check`는 고정 원본 관측 JSON을 다시 읽고 정책·금전 단위·결측시간·출처 상태를 확인한다. 새 브라우저 게임 재실행은 각 게임의 전용 CI가 수행하며, 인덱스만 재계산한 성공을 원본 정상 플레이 전체 검증으로 오인해서는 안 된다.
