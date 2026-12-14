# 증분형 6게임 원본 마이닝 범위·다음 검증 우선순위 (2026-12-14)

**상태 기준:** GitHub 원본 소스 SHA를 고정한 Chromium/Node 실험의 원본 관측(M2)과, 별도 구간 인증(E4/M3), 원본 자료를 재계산한 파생 분석을 반드시 분리한다. 신규 실험 파일과 기존 원본 정규화 레코드 수를 혼용해 진척률을 만들어내지 않는다.

## 6게임 실제 증거와 아직 하지 못한 범위

| 게임 | 최근 공식 원본 검증 구간 | 증거 | 게임 균형 모델 구축 전 중요한 미검증 |
|---|---|---|---|
| Calculator Evolution (CE) | 33ms 원본 루프, 첫 Program 5정책 89.1초, 2정책 299.97초 및 이후 899.91초 실험 PR 진행 | [299.97초 원본 관측](../games/ce/original-program-300s-summary.json) · [899.91초 PR #115](https://github.com/ball7847/incrementalheesoo/pull/115) | CPU·Base 구매가 포함된 원본 장기 자동성장, Reboot→Quantum 단계 |
| Prestige Tree Rewritten (TPT) | 첫 두 P 원본 범위 제한 인증, Vue 원본 save/reload, offlineProd on/off 7200초, 원본 유효 1000시간 오프라인 상한 | [첫 두 P E4/M3 검증](../growth-models/verified-m3-segments.json) · [오프라인 경계 결과](../games/tpt/tpt-offline-limit-boundaries-summary.json) | 실제 사용자 1h/2h 벽시계 경과, 장기 오프라인과 다른 Prestige 계층, 원본/배포 index.html SHA 차이 |
| Antimatter Dimensions (AD) | 빌드된 원본 Vue SPA 3파일 SHA 일치, 신선한 첫 Dimension 실제 DOM 구매 후 10초 실시간 관측 | [첫 차원 원본 동결](../games/ad/first-dimension-browser-summary.json) | 여러 차원 투자/Dimension Boost/Infinity 경로, 루프의 게임초 가상화, 원본 source와 번들 대응 |
| Incremental Mass Rewritten (IMR) | 고정 SHA46 원본 Chromium Rank/Muscler, Rank2 reset 후 600초 Muscler 재투자 | [Rank2 600초 동결](../games/imr/rank2-reinvest-600s-summary.json) | 원본 저장/오프라인, Rank3 이후 및 주요 프레스티지, 전체 투자비용 비교 |
| Shark Incremental | SHA56 원본 첫 Prestige 6387.1초·p1 구매 후 2105.8초 두 번째 UI Prestige, Shard 저축 추가 7200초 실험 진행 | [둘째 Prestige 3600초 M2 동결](../games/shark/second-prestige-browser-summary.json) · [저축 확대 PR #114](https://github.com/ball7847/incrementalheesoo/pull/114) | 저축 정책 둘째 Prestige 도달 여부 7200초 원본 결과 확정 전, 셋째 Prestige, Core·자동화 계층 |
| DodecaDragons (DD) | SHA22 원본 Fresh Gold→Miner→Dragon→Fire→Alchemy→Platinum(자동 획득/수동 전환/강화), Adult Dragon2와 교차 3정책 | [성체 Dragon2 원본](../games/dd/fresh-dragon2-3600s-summary.json) · [Dragon2+Platinum 3정책 동결](../games/dd/fresh-adult-platinum-3600s-summary.json) · [동일 시점 7정책 파레토](../growth-models/dd-native-seven-policy-3600s-frontier.json) | 공개 배포본 index.html/script.js SHA 충돌 2건, 3600초 이후 장기 상위 자원 계층, 가변 인간 클릭 수와 최적 정책 |

## 이번 단계에서 확인된 설계용 교훈 (근거 범위 명시)

1. **DD 전환 수익과 잔액을 혼동하지 않기:** 원본 `platinumConvert()` 수동 실행은 Gold를 소모/초기화한다. Dragon2 정책에서 3,600초 Gold0과 Gold/s 약424,875는 같은 관측과 양립한다. 자동 획득 Platinum만으로도 Upgrade1을 20회 구매하고 Gold/s 약427,815에 도달했으므로, 특정 원본 경로의 수동 전환은 초반 강화의 필수조건이 아니다. [동결](../games/dd/fresh-adult-platinum-3600s-summary.json).
2. **TPT 오프라인 제한에는 단위 계약이 중요:** 공식 설정 `offlineLimit:1`시간인데 원본 저장은 경과를 초로 누적, 반복 생산 한도는 `1×3,600,000`초와 비교하여 브라우저 clock-only 테스트에서 유효 1,000시간 경계가 확인됐다. [6개 원본 경계](../games/tpt/tpt-offline-limit-boundaries-summary.json).
3. **IMR 초기화 후 생산량만 복구하는 것으로 잔액 격차가 지워지지는 않음:** Rank2 구매 후 Muscler를 다시 3개/5개로 되찾아 종료 Mass/s가 같아도 600초 Mass 잔액은 Rank1 유지 정책보다 낮았다. 해당 원본 Rank2 선택/재구매 시각과 미포함 보상을 유지해야 한다. [동결](../games/imr/rank2-reinvest-600s-summary.json).
4. **목적 함수가 다르면 정책 우선순위도 달라짐:** DD 3600초 Gold 잔액·Gold/s만 고려한 원본 관측 7정책 파레토 경계는 4개지만 첫 Dragon 시간까지 포함하면 5개다. 새 원본 실행이 아닌 기존 원본 파생 분석이다. [재현](../growth-models/dd_native_seven_policy_frontier.py).
5. **출시게임 대비 소스 SHA 차이는 제거하거나 숨기지 않기:** DD 20/22 파일, TPT 13/14 파일만 원본·배포 SHA가 일치했다. 원본 GitHub 고정 커밋에서 나온 결과와 현재 공개 서비스가 완전히 동일하다는 보장은 아니다.

## 증거·메트릭 계약 및 재현

- 기존 **6게임·정규화 2,551 레코드·수식 47개** 및 레거시 구간14·정책72·비교쌍34는 기존 DB 집계 기준이다. 새 Chromium 실행 건수는 이 수치에 자동 추가하지 않는다.
- 독립 **E4/M3 범위 제한 인증 구간은 2개**(Shark 첫 s2, TPT 처음 두 P)이고 전체 게임 인증은 0, **엄격 자동 밸런싱 적격은 0**이다. 신규 원본 실행을 M3로 자동 승격하지 않는다.
- 각 원본 실험의 `model_level`, `time_basis`, `original_commit`/`source_commit`, 배포 SHA 예외와 `automatic_balance_ready:false`를 보존한다.
- 원본 JS·HTML 소스와 GitHub Actions 실제 성공 로그만 원본 실행 증거로 인정한다. 1초 원본/가상 게임초/실제 벽시계, 집계 currency 잔액과 생산율 및 사건 도달시간의 관계를 섞지 않는다.
- 전체 Python 검증: `python -m unittest discover -s tests -v`. 별도 파레토 인덱스 재생: `python growth-models/dd_native_seven_policy_frontier.py --check`. 지정 원본 UI 실험은 각 `.github/workflows/*-browser.yml`과 동결 JSON의 회귀 조건을 통해 실행한다.

## 다음 우선순위

가장 먼저 [Shark #114](https://github.com/ball7847/incrementalheesoo/pull/114), [CE #115](https://github.com/ball7847/incrementalheesoo/pull/115)의 **최신 HEAD 원본 CI와 전체 Checks 성공 여부**를 점검해 동결·병합한다. 이어 AD 다차원 경제의 실제 원본 브라우저 장기 생산/구매 경로와 IMR Rank3 이후, CE CPU/Base 실제 구매, Shark 세 번째 Prestige, DD 상위 경제 해금의 source-based milestone을 검증한다. 최적 수익률·예상 사용자 소요시간·전체 설계 진척률은 검증 전에 임의 숫자로 제시하지 않는다.
