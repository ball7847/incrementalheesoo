## PokeTree v1 중지 및 v2 검토용 자동 규칙 동기화 (2026-12-19)

- **상태: PAUSED** — `.github/workflows/poketree-auto-sync.yml`은 `workflow_dispatch`(수동 실행)만 허용한다. 기존 `schedule: 17 */6 * * *`와 `push` 트리거를 제거해 동일한 자동 실패 알림의 반복을 중단했다. 다른 Actions 워크플로에는 영향이 없다.
- **실패 원인 확인:** [2026-12-19 실행 #50487050616](https://github.com/ball7847/incrementalheesoo/actions/runs/50487050616)의 `validate` 잡에서 `GAME LOGIC DRIFT` 감지. `balance-model.js`, `game.js`, `pokemon.js`, `large-number.js`, `package.json` 지문이 연구용 기준과 다르다.
- **단순 해시 교체 금지:** `integrations/poketree/reference.json`은 옛 TL 비용(10×1.76ⁿ 계열), 옛 잎 보너스 35%, 14종 포켓몬, 고정 반지름 모델을 표현하는 `poketree-snapshot-v1` 데이터다. 실제 게임은 TL 초기가격 [10,17] 이후 ×3.5, LL +12%p와 TL2 해금, SL, 누적 시간형 영향력, 다수 포켓몬 및 별도 효과를 도입했다. 단순 지문 갱신은 시뮬레이터의 수치적 일치성을 입증하지 못한다.
- **복구 절차:** (1) 현재 게임 API/저장 v6/강화 비용·생산·영향력·유입·타입 에너지/포켓몬 효과를 명시적으로 조사한다. (2) 스냅샷 v2 및 Python 경제 모델/추출기/유효성검사기를 변경한다. (3) 원본 JS의 틱·구매·유입 추적을 Python과 동일 초기 상태·난수로 비교한다. (4) 변경 데이터가 단순 UI 수정인지 게임 로직 변경인지 구별하되, 지원하지 않는 로직은 반드시 **실패로 차단**한다. (5) 게임 코드와 Python 모델의 회귀/패리티 테스트가 모두 통과한 후에만 정기 트리거를 복원한다.
- 현 시점에는 **자동 동기화가 동작하지 않는다**. 게임 저장소의 배포·자동저장·개별 증분형 게임 마이닝 작업을 중지한 것이 아니다.
- **v2 부분 복구(읽기 전용):** [감사·검증 범위 및 실행법](integrations/poketree/V2-AUDIT.md), [원본 JS 규칙 검사기](integrations/poketree/audit-current-v2.mjs), [독립 Python 검증기](integrations/poketree/validate-v2.py), [수동 실행 워크플로](.github/workflows/poketree-v2-audit.yml)를 추가했다. 2026-12-19 [진단 실행 #50488307667](https://github.com/ball7847/incrementalheesoo/actions/runs/50488307667)에서 원본 JS 및 독립 Python 검증기 모두 종료 코드 0, **3개 정책×360초·1,243개 검증 통과**를 확인했다. 다만 v1 시뮬레이터 교체 및 장시간 tick/arrival·저장 호환성 완전 검증은 미완료다. 구형 v1 정기 실행은 계속 중지하지만, 신규 v2 규칙 검사·검토용 동기화는 6시간 간격으로 별도 운영한다. GitHub Actions PR 생성 권한이 아직 차단돼 있으므로 자동 PR 생성은 저장소 설정 변경 전까지 제한된다.

# 증분형 게임 설계 지식베이스

**2026-12-16: [PokeTree 전용 독립 시뮬레이터 및 6시간 주기 소스 동기화 PR](integrations/poketree/README.md) 추가.** 게임 저장소/배포는 미변경. 14종 포켓몬 해금·확률 유입, TL·LL·RL, 3타입 복합 재화 소비, 가상 구매 전략·난수 시드 포트폴리오, 구조적 공급 감사. 고정 원본 JS와 **240개 항목 제한 대조**를 수행하며 게임 전체·현실시간 동등성이나 자동 밸런싱을 주장하지 않습니다.

**현재 구현 여부를 확인할 때는 [기능 상태 단일 인덱스](docs/current-capabilities.md)를 먼저 확인하세요.** 과거 README/TASKS/HANDOVER 항목은 시점별 개발 이력이며 최신 구현 상태를 대체하지 않습니다.


## 2026-12-15 최상위 제품 목표·마이닝·개발 아키텍처 (새 작업 기준)

> **최종 목표:** 기존 증분형 게임이나 새 기획의 경제/시스템 규칙과 사용자 목표시간을 입력받아, **생산기·업그레이드·자동화·해금·레이어·환생/초기화·마일스톤·엔딩까지 전체 성장구조**의 기존 값 조정 및 신규 콘텐츠를 조건·시각·가격·효과와 함께 설계하는 범용 도구.

**최우선 문서:** [최종 제품·마이닝/검증 운영 규범](docs/whole-game-growth-design-objectives.md) → [아키텍처·상태 전이 구조](docs/whole-game-designer-architecture.md) → [단계별 개발 로드맵](ROADMAP.md) → [다음 실행 과제](TASKS.md) → [인수인계](HANDOVER.md).

- **실제 6게임을 마이닝하는 이유:** 공식·효과 중첩·자동화·레이어·마일스톤·초기화·보존·시간/오프라인 시스템을 찾아 범용 설계 패턴과 정확한 상태 모델을 만들기 위함. 원본 모든 구매 시각 기록이 아님.
- **원본 검증:** 첫·핵심 구매, 해금, 자동화, 레이어 전환, 대표 환생·마일스톤처럼 중요한 사건에서만 시간·재화·전후 상태를 확인한다.
- **장기 계산:** 수일~수주 상당 게임 시간을 **안전한 이벤트 점프 + 정확 적분 + 필요한 구간만 정밀 계산**으로 처리하고 기준 틱과 오차를 대조한다. 이 가속 엔진은 아직 개발 과제다.
- **자동 추천:** 신규 업그레이드·자동화·레이어·마일스톤·환생의 해금 조건/시각, 가격·효과/실행·보존 규칙, 목표 성장속도/수동 부담/다른 콘텐츠 영향까지 비교한다. 미지원 기능을 완료로 표시하지 않는다.
- **Shark 실제 사용자 기록:** 첫 엔딩까지 **현실 경과 28일**, 중단/방치 포함, **최적 전략 아님**. 이 기록을 시뮬레이터가 무조건 맞춰야 하는 최적 시간이나 게임 내부 활성 플레이시간으로 취급하지 않는다.

**현재 상태:** TPT 일부 원본 기반 업그레이드 1~2개 가상 설계, CE Money 95개 짧은 구간의 부분 계산 검증, 6게임 원본 레코드 247개/내부 참조 170개 감사. **완전한 다중 레이어/자동화 신규 설계·장기 고속 시뮬레이터는 미완료.** 전체 원본게임 인증 0·엄격 자동밸런스 적격 0을 유지한다. 아래의 과거 마이닝·실험 이력은 삭제하지 않았으며 새 제품 기준과 구분해서 읽어야 한다.

---

## 최신 (2026-12-15): 실제 원본 → 신규 게임 성장구조 설계 도구

[원본 6게임 실측·설계도구 교차검증 최신 요약](docs/growth-design-source-calibration-status-20261215.md). **TPT 초기 P/p11/P 원본 87시점×3수치 261건 오차 검증**, **Shark 첫·둘째·셋째 Prestige 실제 UI 3투자 정책 비교**, **Calculator Evolution CPU/Base 실제 UI 구매 5정책**을 근거로, 범용 경제 시뮬레이터에 이벤트 시점 재화·생산율 대조·원본 바이트 SHA 검증·비지배 정책 비교가 실제 구현됐다. [신규 설계 도구 사용 설명](balance/README.md). 이는 전체 게임 자동 밸런싱이나 원본 6게임의 완전한 등가성 인증을 뜻하지 않으며, **범위 제한 E4/M3 2구간/전체게임0/엄격 자동밸런싱 적격0**은 유지한다.


## 2026-12-14 새 원본 경로·병합 현황 (이 항목이 아래 역사적 진행 기록보다 최신)

- **DD 원본 상위 성장 경로 병합**: [#108 Fire/Alchemy](https://github.com/ball7847/incrementalheesoo/pull/108) · [#109 Platinum 3정책](https://github.com/ball7847/incrementalheesoo/pull/109) · [#110 Adult Dragon2](https://github.com/ball7847/incrementalheesoo/pull/110) · [#112 Adult Dragon2×Platinum](https://github.com/ball7847/incrementalheesoo/pull/112). 고정 원본 SHA 22파일·배포 SHA 충돌2건 유지. Dragon2 1,955게임초, Alchemy 2,250게임초, 이후 자동 Platinum만으로 Upgrade1 20회 가능한 정책을 원본 Chromium에서 확인. [정식 동결](games/dd/fresh-adult-platinum-3600s-summary.json).
- **TPT 원본 오프라인 단위 오류 경계 병합**: [#111 7,200초](https://github.com/ball7847/incrementalheesoo/pull/111) · [#113 1,800~3,600,001초](https://github.com/ball7847/incrementalheesoo/pull/113). 공식 설정 1시간 vs 첫 경제틱 원본 유효 제한 1,000시간을 원본 저장/페이지 재로드/브라우저 시계 입력으로 확인. [6정책 동결](games/tpt/tpt-offline-limit-boundaries-summary.json). 실제 사람이 1,000시간 기다린 자료는 아님.
- **IMR 초기 Rank2**: [#97](https://github.com/ball7847/incrementalheesoo/pull/97) · [#105](https://github.com/ball7847/incrementalheesoo/pull/105), 실제 Muscler0 리셋 후 600게임초 재구매 및 Mass 잔액 격차 검증. **CE** [#106](https://github.com/ball7847/incrementalheesoo/pull/106) 299.97초 원본 2정책. **DD** 원본 3,600초 투자 보유액·속도 [#99](https://github.com/ball7847/incrementalheesoo/pull/99) · [#101](https://github.com/ball7847/incrementalheesoo/pull/101) · [#102](https://github.com/ball7847/incrementalheesoo/pull/102) · [#103](https://github.com/ball7847/incrementalheesoo/pull/103) · [7정책 파레토 #107](https://github.com/ball7847/incrementalheesoo/pull/107).
- **CE 899.91초 원본 확장 병합 완료**: [#115](https://github.com/ball7847/incrementalheesoo/pull/115), 전체 CI 11/11 후 본선 병합. [Money·Digits 고정 원본](games/ce/original-program-900s-summary.json). **Shark 저축 7200초 #114도 원본 56파일·최신 CI 11/11 성공 후 main 병합**(`ffd820b`). [둘째 Prestige 동결](games/shark/second-prestige-7200s-summary.json): 저축 시 첫 Prestige 이후 +6387.1초, p1 즉시 구매 시 +2105.7초에 둘째 Prestige 가능.
- [**6게임 원본 마이닝 범위·미검증 목록**](reports/native-six-game-research-coverage-20261214.md). 이전 6게임·정규화 2551·수식47·레거시14구간/72정책/34비교쌍은 기존 DB 수치이며 새 원본 실험과 합산 금지. **독립 E4/M3 인증 2개 구간, 전체 게임 인증0, 엄격 자동 밸런스 적격0** 유지.


## 2026-12-14 원본 브라우저 마이닝 최신 병합 결과

- **IMR 원본 Rank·Muscler 6정책**: [#88](https://github.com/ball7847/incrementalheesoo/pull/88) · [100초 원본 결과](games/imr/rank-muscler-dom-100s-summary.json). 고정 46파일 SHA와 실제 HTML onclick Rank/Muscler를 Chromium 20Hz로 검증, M2.
- **DD 최초 Dragon/Gold 투자 600초 5정책 → 1200초 3정책**: [#89](https://github.com/ball7847/incrementalheesoo/pull/89) · [#92](https://github.com/ball7847/incrementalheesoo/pull/92) · [1200초 실제 원본 고정 관측](games/dd/fresh-miner-dragon-1200s-summary.json). 3600개 1초 체크포인트, 공개 배포와 고정 GitHub 원본 해시2개 차이 유지.
- **CE 최초 89.1게임초 프로그램 전환 원본**: [#93](https://github.com/ball7847/incrementalheesoo/pull/93) · [관측 JSON](games/ce/program-schedules-browser-summary.json). 원본 33ms 게임 루프와 HTML Program 클릭 5정책, M2.
- **AD 실제 첫 Antimatter Dimension 구매**: [#90](https://github.com/ball7847/incrementalheesoo/pull/90) · [관측 JSON](games/ad/first-dimension-browser-summary.json). 원본 3개 배포 SHA 확인 및 새 Vue UI 구매·생산 시작, M2.
- **정책 설계 조회·분석 통합**: [#91](https://github.com/ball7847/incrementalheesoo/pull/91) · [#94](https://github.com/ball7847/incrementalheesoo/pull/94) · [#95](https://github.com/ball7847/incrementalheesoo/pull/95) · [#96](https://github.com/ball7847/incrementalheesoo/pull/96) · [#98](https://github.com/ball7847/incrementalheesoo/pull/98) · [#100](https://github.com/ball7847/incrementalheesoo/pull/100). 원본 4게임·16정책 유형별 인덱스, DD 60초 유동성 관측 및 목표별 파레토/조건 질의. **원본 새 실행과 파생 분석의 결과 건수 중복 합산 금지**.
- **엄격 상태 유지**: 6게임·정규화 2551·수식47, 레거시 M1/M2 14구간·72정책·34비교쌍, 별도 범위 제한 E4/M3 **2구간만**, 전체 게임 완전 인증0·엄격 자동 밸런싱 적격0. 신규 브라우저 실행을 자동 M3 승격하지 않는다.


## 2026-12-14 원본 브라우저 정책 마이닝 추가

- [IMR 원본 DOM Rank/Muscler #88](https://github.com/ball7847/incrementalheesoo/pull/88): 100초×6정책, 600개 관측 체크포인트, 20Hz, main 병합 `d32cc18`. [동결 데이터](games/imr/rank-muscler-dom-100s-summary.json).
- [DD Gold/Miner/Dragon #89](https://github.com/ball7847/incrementalheesoo/pull/89): 600초×5정책, 3,000개 관측 체크포인트, 원본 코드 SHA 22개 중 배포 대조 2개 충돌, main 병합 `4ba2937`. [동결 데이터](games/dd/fresh-miner-dragon-600s-summary.json).
- [두 게임 목표별 경계 보고서](reports/native-policy-two-objective-frontiers-20261214.md) · [재현 JSON](growth-models/native-policy-frontiers.json) · [검증 스크립트](growth-models/native_policy_frontiers.py). 새로운 원본 실행이 아닌 M2 관측치 파생 분석이며 E4/M3 인증 2구간 및 자동 밸런스 적격 0 유지.


## 최신 독립 원본 게임 3종 브라우저 진행 (2026-12-14)

- **IMR 원본 첫 Rank 직접 검증**: [PR #87](https://github.com/ball7847/incrementalheesoo/pull/87) 전체 CI 8/8 통과·main 병합. [공식 소스46개 SHA 고정 Chromium 20Hz](games/imr/first-rank-browser-90s-summary.json)으로 90초×방치·첫 Rank 정책을 비교했다. 첫 Rank 허용 및 원본 `RANKS.reset('rank')` 실행 5.10게임초(기존 부분 VM은5.05초), 방치 Mass180 근처, Rank 후 Mass84.9. [근거·오차 보고서](reports/imr-first-rank-original-chromium-20261214.md). 원본 함수 직접 호출이며 실제 UI 클릭은 미검증(M2), 자동 밸런싱 적격 false.
- **Shark 2회차 Prestige 실제 UI**: [PR #84](https://github.com/ball7847/incrementalheesoo/pull/84) 전체 CI 8/8 성공·main 병합. [첫 Shard 재투자/저축 원본 두 정책](games/shark/second-prestige-browser-summary.json) 중 p1 재투자 정책은 첫 Prestige 후2,105.7초에 다음 Prestige 가능, 2,105.8초 원본 UI 리셋 성공; 저축은3,600초 내 미도달(null).
- **공식 범위 제한 E4/M3 구간은 여전히 2개**: [검증 전용 인덱스](growth-models/verified-m3-segments.json)에서 Shark 첫 s2와 TPT 첫 두 Prestige를 분리한다. 추가 Shark/IMR 원본 실험을 자동 M3 인증에 중복 산입하지 않는다. 기존 6게임 레거시14구간·72정책·34정책비교 및 자동 밸런싱 적격0 유지.

## 최신 확장 — 2026-12-14 원본 성장·저장 복귀

- [**범위 제한 E4/M3 검증 구간 전용 인덱스**](growth-models/verified-m3-segments.json): [PR #85](https://github.com/ball7847/incrementalheesoo/pull/85) 전체 CI 8/8 통과·main 병합. 기존 M1/M2 14구간과 별도로 **Shark 첫 s2 / TPT 두 번째 Prestige 총 2구간**을 소스 체크포인트·결측값·경로 한계와 함께 조회할 수 있다. `python growth-models/verified_m3_catalog.py --check --game tpt`로 근거 감사를 실행한다.
- [**TPT 실제 저장·새로고침·두 번째 Prestige 복귀**](reports/tpt-native-save-reload-second-prestige-20261214.md): [PR #86](https://github.com/ball7847/incrementalheesoo/pull/86) 전체 CI 8/8 통과·main 병합. 공식 고정 GitHub 원본 5초 Points4.99999999999999 상태에서 원본 `save()`→localStorage→페이지 실제 reload→`load()/fixSave()` 이후 10.05초 두 번째 Prestige UI 성공. `offlineProd`는 원본 설정으로 끈 상태라 **오프라인 보상 검증은 아님**. 공개 배포 index.html과 고정 원본 해시 차이 유지.
- [**Shark 첫→두 번째 Prestige 실제 원본 브라우저 병합**](reports/shark-second-prestige-source-native-20261214.md): [PR #84](https://github.com/ball7847/incrementalheesoo/pull/84) 전체 CI 8/8 성공·main 병합. 첫 Prestige 6,387.1게임초 후 첫 Shard 저축은 추가 3,600초 내 다음 Prestige 미도달(null), p1 즉시 재투자는 **+2,105.7초에 다음 Prestige 가능, +2,105.8초 실제 UI 리셋**, 누적 Shard2개. [고정 원본 증거](games/shark/second-prestige-browser-summary.json). 두 번째 Prestige는 M2 원본 정책 실험이며 별도 독립 교차대조 전 M3 구간 수 증가 아님.
- **안전 제한**: 현재 인증 E4/M3는 검증된 **두 성장 구간**에만 적용되며, 전체 게임·모든 입력/오프라인·사람 평균 플레이시간을 인증하지 않는다. 엄격 자동 밸런싱 적격 **0개**. 원본 게임 간 재화량의 직접 비교 및 사용자 게임에 원본 수치 임의 적용은 금지한다.

## 최신 원본 브라우저 성장 검증 및 투자 설계 근거 (2026-12-11)

- **공식 Shark Chromium 첫s2 E4/M3 단일 구간 인증**: [원본 56파일 SHA-256, 33 체크포인트, 가상 10/30Hz 검증](growth-models/shark-first-s2-m3-evidence.json). 10Hz 조기 s1 구매 정책의 첫 s2 188.2초, 미투자 기준선은 320초 내 미도달. M3는 이 **한 구간**의 라벨이다.
- **첫 Prestige 원본 경로**: [초기 3600초 2정책 결과](reports/shark-first-prestige-browser-3600s-20261211.md)에서 첫 Prestige 미도달; [6387초 실제 가능 조건 및 UI 리셋](https://github.com/ball7847/incrementalheesoo/pull/76)은 **PR #76 전체 CI 통과·main 병합 완료**. 첫 가능 조건 6,387.0 가상 게임초, 실제 원본 UI 리셋 6,387.1초, Prestige Shard 1개 지급과 초기화까지 검증했다.
- **추가 원본 투자 패턴 4종**: [기계 판독 투자 설계 인덱스](growth-models/investment-evidence-extension.json) · [재현 코드](growth-models/build_investment_patterns.py) · [근거와 한계](reports/investment-pattern-evidence-extension-20261211.md). Shark E4/M3, CE E3/M2, DD E2/M1 투자시점/가용재화/전환 문턱/일괄 구매 예외. 기존 6개 설계 패턴에 추가되지만 14구간·72정책 집계와 중복 합산하지 않는다.
- **600초 성장 페이싱 검증 완료**: [PR #80](https://github.com/ball7847/incrementalheesoo/pull/80) 전체 CI 통과·main 병합. 600~6,000초의 [원본 체크포인트 10개](games/shark/first-prestige-7200-pacing-checkpoints.json)를 재실행해 정체와 급성장 구간을 구분했다. 원본 첫 Prestige의 사용자 실제 플레이 시간이나 최적성은 증명되지 않았다.
- **Shark 첫 Prestige 이후 120초 투자 실측 병합**: [PR #81](https://github.com/ball7847/incrementalheesoo/pull/81) 전체 CI 8/8 통과. [원본 Shard 저축 vs p1 구매](games/shark/post-prestige-p1-120s-summary.json)를 각각 fresh Chromium에서 재생해 투자 시 누적 Fish 약 18.45배, Fish/s 10.8배 관측. [실행/한계 보고서](reports/shark-post-prestige-p1-investment-120s-20261211.md). p1 단독 배율이 아니라 이후 구매 누적 결과.
- **TPT 실제 화면 2회 Prestige 병합**: [함수 원본 브라우저 #79](https://github.com/ball7847/incrementalheesoo/pull/79)와 [실제 Vue UI #82](https://github.com/ball7847/incrementalheesoo/pull/82) 모두 전체 CI 통과·병합. [3정책 결과](games/tpt/tpt-native-ui-two-prestige-summary.json): p11 즉시 두 번째 P 10.05초, 2초 지연12.05초, p11 미구매25초 미도달. 배포/고정 GitHub 원본 14파일 중 index.html만 해시 불일치 기록.
- **TPT 범위 제한 E4/M3 인증 완료**: [PR #83](https://github.com/ball7847/incrementalheesoo/pull/83) 전체 CI 8/8 성공·main 병합. [인증 JSON](growth-models/tpt-scoped-two-prestige-m3-evidence.json)에서 고정 GitHub 원본 두 번째 Prestige 구간 3정책·47개 UI/원본 함수 체크포인트 대조. **공개 배포 index.html과 SHA 불일치**가 있으므로 고정 원본 버전에 한정된다. 현재 공식 범위 한정 E4/M3 구간 **2개(Shark 1, TPT 1)**, 엄격 자동 밸런싱 적격 **0개**.

## 6게임 공통 설계 증거 인덱스 (2026-12-11)

[원본 동결 데이터로 매번 재계산하는 6개 성장 설계 패턴](growth-models/design-pattern-evidence.json) · [6게임 인과/투자 회수 비교와 한계](reports/cross-game-design-patterns-20261211.md) · [데이터 생성기](growth-models/build_design_pattern_index.py). 환생 보상 투자/저축, 비선형 환생 생산, Stage3 성장·유동성, 투자 마감시간별 정책 역전, 수치 틱 민감도, 해금·리셋 조건을 **각 게임 원본 M1/M2 증거에 연결**해 보관한다. `python growth-models/build_design_pattern_index.py --check`로 재현한다.

**주의:** 기존 6게임 설계 패턴 6종은 주로 E2/E3·M1/M2 부분 실험에 근거한다. 이후 **Shark 초기 상태→첫 s2 구매에 한정된 E4/M3 성장 구간 1개**를 [원본 Chromium 교차검증](growth-models/shark-first-s2-m3-evidence.json)으로 인증했다. 게임 전체 M3는 아니며 **엄격 자동 밸런싱 적격0**이다. 이 자료만으로 사용자 게임 수치를 자동 확정하지 않는다.

## 현재 적용 중인 마이닝 운영 방식 (2026-12-11 전환)

**현재 표준은 원본 함수 수집량 중심이 아니라 검증된 성장 구간 중심이다.** 사용자 게임의 기획/아이디어를 실제 수치 설계와 연결하기 위해 `목표 이벤트 → 원본 규칙·해금·비용 → 연속 상태 전이 → 기준선/정책 비교 → 설계 가설` 순서를 우선한다. 원본 출처 SHA, 스키마, CI와 엄격한 자동 밸런스 게이트는 유지한다.

- **[상세 운영 가이드](docs/growth-model-first-mining.md)** — 증거 E0~E5, 성장 모델 M0~M5, 우선순위·성장 구간 6단계, 완료 기준·제한 사항.
- [성장 구간 작업장](growth-models/README.md) · [작성 템플릿](growth-models/SEGMENT-TEMPLATE.md) · [게임 간 동일 지표 계약](comparisons/metric-contracts.md).
- [최우선 실행 항목](TASKS.md) · [진행 기준](PROGRESS.md) · [인수인계](HANDOVER.md). 기존 파일의 과거 수치(247/700/2,430 등)는 **시점별 기록**이다. 현재 요약 표는 `PROGRESS.md`의 2,551 레코드·47 수식을 참조한다.

새 운영 지침 문서 작성은 **원본 성장 모델 M3 인증이나 자동 밸런싱 자료의 즉각적 준비를 뜻하지 않는다.** 다음 개발부터 단계별로 재분류·재실행한다.

---


6개 웹 증분형 게임의 성장 구조, 수치 연산, 프레스티지와 자동화 설계를 검증 가능한 형태로 기록하는 독립 연구 저장소다. 장기 목표는 목표 성장 시간으로부터 수치를 역산하고, 새로운 게임의 설계를 시뮬레이션과 민감도 분석으로 검증하는 것이다.

## 현재 상태

초기 조사와 기반 구축을 마쳤다. 배포 HTML과 같은 사이트에서 로드하는 외부 JS를 대상으로 6개 게임에서 154개 파일을 대조했다. 151개 파일의 바이트가 일치했다. 비교 범위는 해당 진입 페이지의 직접 참조에 한하며, 전체 배포나 콘텐츠 완성도를 나타내는 수치로 사용할 수 없다. 게임별 콘텐츠 모집단은 미확정이다.

| 게임 | 분석 기준 | 일치/비교 | 난이도 |
|---|---|---:|---|
| Calculator Evolution | 웹 1.1.37, Singularity 스크립트 1.1.37.1 | 13/13 | 낮음~중간 |
| Prestige Tree Rewritten | 웹 1.3.1 및 일치하는 원본 JS | 13/14 | 중간 |
| DodecaDragons | 웹 1.0.0 계열의 파일별 해시 | 20/22 | 중간~높음 |
| Shark Incremental | 웹 해시 및 원본 커밋, 저장 형식 3 | 56/56 | 높음 |
| Incremental Mass Rewritten | 웹 해시 및 원본 커밋 | 46/46 | 매우 높음 |
| Antimatter Dimensions | 웹 빌드와 배포 커밋이 가리키는 소스 커밋 | 3/3 | 매우 높음 |

- [게임별 조사와 출처](sources/README.md)
- [게임·버전 인덱스](sources/games.json)와 [파일별 비교 근거](sources/deployment-evidence.json)
- [초기 개발 가이드와 단계별 승인 기준](docs/development.md)
- [레코드 JSON Schema](schemas/record.schema.json)와 [기준 검증 테스트](tests/test_evidence.py)

오프라인 검증은 저장소 루트에서 `python -m unittest discover -s tests -v`로 실행한다. 스키마 검사에는 `jsonschema`가 필요하다. 게임 파일을 다시 확인하려면 `python tools/check_deployment.py ce`처럼 게임 ID를 전달한다. 라이브 변경은 해시 불일치로 보고되며, 기존 증거 파일은 유지된다.

## 본 마이닝 작업

6개 게임의 인벤토리·대표 수식과 초기 성장 모델을 추가했다. 정규화 레코드와 원본 증거는 [통합 SQLite 조회](database/README.md)로 검색할 수 있다. 총 4,464개 후보와 247개 레코드, 그중 수식 47개가 등록됐다. 전체 콘텐츠 모집단과 후기 진행 검증은 진행 중이다.

- [게임별 진행표](PROGRESS.md) · [결과와 검증 범위](reports/phase-02.md) · [재개 절차](HANDOVER.md)
- [로드맵](ROADMAP.md) · [작업 목록](TASKS.md) · [의사결정](DECISIONS.md) · [열린 문제](ISSUES.md)
- [비교](comparisons/README.md) · [설계 패턴](design-patterns/README.md) · [AI 설계 가이드](design-guide/README.md) · [밸런스 CLI](balance/README.md)


## 정규화 확장 (2026-12-10)

DodecaDragons의 정적 비용 상수 153개 및 업적 요구 상수 300개를 정규화해, 전체 레코드는 **700개**(기존 247+453)가 되었다. 이는 전수 마이닝 완료율이 아니며 효과·조건·후기 진행 검증은 계속 남아 있다. [근거·범위 감사](reports/inventory-lineage-audit.md)와 [진행표](PROGRESS.md)를 참고한다.


## 2026-12-10 정규화 추가 및 사용 범위

TPT Rewritten 정적 선언 531개, DD 기본 상태·명칭 244개, IMR Decimal 비용 속성 955개를 추가하여 **6개 게임 정규화 2,430개**로 확장했다(기존 700 + 1,730). 기존의 **47개 대표 수식**은 유지한다. 정규화 레코드 수가 실제 효과·해금·초기화 검증 완료 수는 아니다.

IMR 비용 속성에는 **비유한 수치 엔진 출력 368개**가 포함되며, 수치 시뮬레이터에 무조건 반영하면 안 된다. [IMR 비용 감사](reports/imr-runtime-costs-20261210.md) · [AI 밸런싱 준비 감사](reports/design-readiness-20261210.md)를 참고한다.


## 고정 원본 실행 감사 (2026-12-10)

[게임 6종 원본 런타임 CI](reports/runtime-regression-20261210.md)가 추가되었다. DD에서는 1,503개의 광부 구매 상태를 비교해 개별·일괄 구매 차이를 재현했고, IMR에서는 955개 비용 표본과 원본의 초대형 가수 재현성 한계를 분리했다. 코드는 CI에서 검증되지만 원본 게임 전수 성장 재현은 아직 미완료다.


## Shark 원본 비용 함수 표본 (2026-12-10)

Shark Incremental 업그레이드 비용 함수 23개를 원본 실행에서 레벨 0·1·2로 관측해 69개 수치를 기록했다. [검증 범위](reports/shark-cost-probe-20261210.md). 6게임 정규화 레코드 **2,453개**, 수식 **47개**. 전체 원본 시스템의 실행 검증과 장기 성장 재현은 계속 미완료다.


## Shark 전체 등록 비용 함수 초기 표본 확장

Shark 비용 함수 117개(자동화·업그레이드·고유 시스템)를 고정 원본 실행에서 레벨 0·1·2로 관측한 **351개 출력**을 기록했다. 전체 정규화 레코드 **2,547개**, 대표 수식 **47개**. 비용 함수 출력과 실제 구매가격·해금 조건은 별도 검증 대상이다. [상세 범위](reports/shark-extended-cost-probe-20261210.md).


## Shark s1 실제 구매 상태 검증

원본 고정 코드에서 `s1`의 구매 가능 여부와 개별 구매·최대 구매 잔액을 8개 상태에서 실행했다. 최대 구매는 중간 단계 비용 합계가 아니라 마지막 레벨 비용을 차감한다. [원본 실험](reports/shark-purchase-paths-20261210.md). 6게임 정규화 레코드 **2,549개**(대표 수식 **47개**).


## Shark 다중 재화 구매 실행 검증

s1에 이어 s2(Fish)와 p1(Prestige Shards)의 해금 및 구매 금액을 원본 8개 상태에서 확인했다. [결과](reports/shark-multi-currency-purchase-20261210.md). 6게임 정규화 **2,551개**.

## Shark 리셋 및 구매 정책 정적 감사

[리셋 8종·구매 정책 및 공식 7종](reports/shark-reset-matrix-20261210.md)의 고정 원본 분석과 독립 회귀 테스트를 추가했다. 신규 테스트 결과는 CI에서 확인하며 정규화 합계는 변경하지 않았다.

## Shark 조건부 리셋과 자동화 후속 검증

[원본의 조건부 리셋 26개 시나리오와 자동화 구매 10개 시나리오](reports/shark-conditional-reset-automation-20261210.md) 추가. 게임 설계에서는 개별 보존 효과가 연쇄 리셋에서 다시 초기화될 수 있음을 구분한다. 정규화 합계는 2,551개로 유지.

- 자동화 23종의 초기 비용·통화·상한·30FPS 최소 주기: [원본 실행 데이터](games/shark/automation-interval-samples.json) · [검증 재실행](games/shark/automation-interval-probe.cjs).

## Shark Prestige / Core 보상 곡선

[58개 원본 실행 표본](reports/shark-prestige-core-gain-20261210.md)을 기록했다. 누적 Fish 기반 Prestige 48개 및 누적 Prestige 기반 Core 10개를 주입 상태에서 대조했다. 정규화 합계는 변경하지 않았다.

## DD Miner 구매 정책 확장 검사

[6,003개 원본 상태의 개별·일괄 구매 비교](reports/dd-miner-bulk-expanded-20261210.md)에서 503건의 광부 수 불일치를 관측했다(검사된 조건의 8.38%). 성장 시간의 오차율은 별도 검증 대상이다.

## DD 시간축 구매 정책 검증

[원본 구매 함수 이용 9정책 × 300초](reports/dd-native-time-policy-20261210.md). 원본 2개 구매 명령을 직접 호출하지만 생산·클릭 스케줄은 별도의 고정 시간 모델이므로 전체 브라우저 시뮬레이션과 구분한다.

## DD 고정 시간 갱신 대조

[공식 배포 150ms 생산 캐시 / 500ms Gold 적립 검증](reports/dd-update-cadence-equivalence-20261210.md). 9개 300초 제한 모형에서 기존 결과와 일치하나 브라우저 이벤트 큐·고급 콘텐츠는 포함하지 않는다.

## TPT 계층 콜백 AST 지도

[TPT 원본에서 계층 선언 31개와 함수 2,116개, 헬퍼 참조 1,165건](reports/tpt-callback-dependency-audit-20261210.md)의 위치를 추출했다. 이 수는 실제 실행 완료 수나 게임 콘텐츠 수가 아닌 정적 소스 호출 지점 수다.

## TPT 초반 표시 조건 직접 실행

[15개 layerShown 원본 함수 × 7개 주입 상태 = 105개 실행 결과](reports/tpt-layer-shown-runtime-20261210.md). 표시 여부는 실제 도달 및 구매 가능 여부와 분리했다.

## TPT 전체 31계층 표시 판정

[31개 원본 layerShown 메서드 × 17개 조건 = 527개 직접 실행](reports/tpt-all-layer-visibility-20261210.md). 초기 상태에서 p+a 표시, a21과 scShown의 AND, t/s의 OR 분기 확인. 전체 게임 해금 경로는 미검증.

## TPT 리셋 보존 정책 1,040개 실행 상태

[5개 원본 doReset 콜백 × 13개 리셋 주체 × 16개 마일스톤·업적 조건](reports/tpt-reset-retention-matrix-20261210.md). 직접 `layerDataReset` 호출 560건, 보존 187건. 주체 ID와 마일스톤의 복합 조건을 검증했다.

## TPT Space 저장 상태 리셋 함수 결합 실행

[원본 layerDataReset 연결 8개 상태](reports/tpt-space-integrated-reset-20261210.md): `spent`와 `spentOnBuyables`를 혼동하지 않도록 별도 추적하며, 실험 대체 함수의 한계를 표시했다.

## DD Fire 강화 구매·일괄 구매 정책

[Fire 6강화 × 16잔액의 96개 원본 실행](reports/dd-fire-native-purchase-20261210.md). 1개 구매 레벨 불일치와 34개 잔여 Fire 문자열 차이를 기록했으며, 연속 생산과 최적 전략은 별도 검증한다.

## DD Dragon Gold 보유 요구와 지출 분리

[Dragon 10단계·해금 함수 37개 원본 실행](reports/dd-dragon-threshold-audit-20261210.md). 1~4 단계 강화에서 요구 Gold를 소비하고 5~10에서는 보유 문턱만 확인하는 정책을 재현했다.

## DD Gold–Fire–Dragon 30분 통합 초기 경제

[8개 가상 구매 정책과 480개 시간 관측](reports/dd-gold-fire-dragon-1800s-20261211.md). 개별 광부 구매에서 Dragon과 Fire 탭이 각각 9초·7초 빨리 해금되었지만 전체 브라우저 게임 실측은 아니다.

## DD 성체 Dragon 첫 도달 저축 정책

[광부 구매를 중단하고 Gold 250만을 모으는 4개 모델](reports/dd-adult-dragon-savings-14400s-20261211.md)에서 성체 Dragon Stage2 진입과 Fire/s ×100를 원본 코드로 관측했다. Fire 강화1 구매는 검사한 두 광부 정책에서 성체 진입을 540초 앞당겼다.

## TPT 전체 28종 doReset 원본 함수 직접 실행

[28개 `doReset` 정적 효과 지도](reports/tpt-all-reset-effect-map-20261211.md)와 기존 5개 1,040회·[추가 10개 630회](reports/tpt-other-reset-callbacks-20261211.md)·[나머지 13개 936회](reports/tpt-remaining-reset-runtime-20261211.md)를 고정했다. **28개 원본 메서드 합계 2,606회 격리 실행**이며 전체 rowReset·저장·정상 플레이 종단 검증은 아니다.

## 성장 모델 중심 전환 적용: 6게임 10개 구간 (2026-12-11)

[기존 원본 실험의 성장 구간 레지스트리](growth-models/segment-registry.json)에서 6게임·10구간·46정책을 통합했다. 36개 목표 도달/10개 미관측, [동일 구간 정책 비교 16쌍](growth-models/policy-comparisons.json)(12쌍 양쪽 도달·4쌍 미도달), [정확한 범위·계산 보고서](reports/growth-segment-portfolio-20261211.md)를 포함한다. 이는 **새 정상 플레이 시뮬레이터가 완성된 것이 아니라 기존 부분 실험의 재분류**다. E4/M3·자동 밸런스 입력 적격성으로 승격하지 않는다.

## TPT 원본 초기 8계층 리셋 최종 상태 통합 (2026-12-11)

[8개 원본 계층의 `rowReset`→`doReset`→`layerDataReset` 실제 연쇄 24개](reports/tpt-early-integrated-rowreset-20261211.md)에서 보존 필드의 최종값을 검증했다. 기존 28콜백 개별 호출에 더해 **E3 범위의 부분 통합 증거**를 확보했으나 정상 플레이 성장 모델 M3나 전체 저장 복구는 미확정이다.

## TPT 첫 Prestige 원본 실행 경계 (2026-12-11)

[원본 요구량·리셋 가능 여부·P 보상·최종 값 11개 경계](reports/tpt-first-prestige-native-boundaries-20261211.md)를 고정했다. 최초 Points 10이면 P 1, 40이면 P 2. 정상 게임에서 해당 Points에 도달하는 시간은 포함되지 않았으므로 M3 성장 모델 인증으로 간주하지 않는다.

## Shark 원본 s1 투자 후 잔고 회복 42초 (2026-12-11)

[원본 3개 정책의 42초 수익·비용 추적](reports/shark-s1-investment-42s-20261211.md). 첫 s1 투자 시점 21.7333초, 1회 구매 정책의 기준선 Fish 잔액 역전 시점 25.9333초. 반복 s1 18회는 생산량을 크게 높이지만 42초 내 잔액 역전 없음. 모두 지정된 30FPS 인위적 구매 정책의 결과다.

## TPT 첫 원본 연결 성장 구간: P1→p11→다음 P (2026-12-11)

[원본 첫 Prestige·p11 구매·Point 생산·다음 Prestige를 연결](reports/tpt-p11-two-prestige-cycle-20261211.md)했다. 최초 10 Points→P1→p11 비용1P→기본 1 Points/s, 즉시 구매 정책의 두 번째 P10초(실험적 0.5초 틱). p11 미구매 시 25초 내 다음 P 미도달. 정상 브라우저 재생은 미검증(M2).

## IMR Rank·Muscler 90초 원본 부분 성장 분석 (2026-12-11)

[원본 Rank 이후 Muscler 투자 5개 정책 90초](reports/imr-rank-muscler-90s-20261211.md): Rank-only 대비 1회 구매는 Mass 잔액을 25.10초, 3회 구매는 38.45초에 회복. 투자→생산량 증가→보유량 역전의 시간차를 확인했으나 전체 정상 진행·장기 최적 경로는 아직 미검증(M2).

## DD Stage2 이후 Fire2·4·5 투자와 목표 시간 역전 (2026-12-11)

[14개 원본 구매·생산 부분 경로](reports/dd-post-adult-fire-investment-14400s-20261211.md)를 4시간 기존 제한 모델 종료 상태에서 추가 4시간 확장하고 [6게임 11구간·60정책 통합 레지스트리](growth-models/segment-registry.json)에 편입했다. Fire1 미구매 상태에서는 Fire2+4 대비 Fire2+4+5가 Gold2천만 목표에 31초 느렸지만 Gold10억 목표에 2904.5초 빨랐다. Stage3 1조 Gold는 14개 전부 미도달; Alchemy/Platinum/전체 UI 경로 미포함으로 M2 유지.

## CE CPU·Base 첫 구매 정책과 성장 구간 12개 (2026-12-11)

[원본 CPU/Base 첫 구매 240초·5정책](reports/ce-cpu-base-purchase-order-240s-20261211.md): CPU 우선은 두 구매를 136.983초에, Base 우선 저축은 144.111초에 완료해 **7.128초 차이**. [공통 성장 레지스트리](growth-models/segment-registry.json) 6게임·12구간·65정책, 29정책 쌍(양쪽 관측20·한쪽 미관측9). 독립 원본 정상 브라우저 진행이나 장기 Reboot/Quantum을 포함하지 않는 M2 부분 결과다.
