# 마이닝 진행표

## 2026-12-16: PokeTree 자동 데이터 동기화 도입

[실행·가이드](integrations/poketree/README.md). 원본 PokeTree `main`을 UTC 6시간 간격 및 수동 실행으로 확인하고, 지원 규칙 데이터만 자동 추출한다. 알고리즘 변경/새 규칙은 차단하며 JS↔Python 초기 600초 3정책 체크포인트와 유닛 테스트 성공 시에만 검증된 JSON을 연구 저장소 검토용 PR로 제안한다. 게임 저장소/실제 게임은 수정하지 않는다. 최초 무변경 원본 검사는 정상 종료했으며, 긍정/부정 가상 패치 테스트는 별도 CI 추적. 자동 병합/시계 완전 동등성 인증 아님.

---

## PokeTree 별도 시뮬레이터 — 2026-12-16 신규 독립 연결

[PokeTree 전용 어댑터와 실행법](integrations/poketree/README.md) · [부분 구현 기능 인덱스](docs/current-capabilities.md). 별도 연구 저장소에 14종 해금, GP·타입에너지 생산/소비, TL·LL·RL, 시드별 유입 및 구매 정책 비교, 리포트와 정적 공급 검증을 구현했다. 별도 GitHub Actions에서 고정된 원본 JS 커밋의 **240개 경계 계산/상태 대조가 통과**했으며 전체 플레이 패리티가 아니다. 게임 저장소와 배포는 변경하지 않았다. 기존 TL10 300초 목표는 **폐기**됨.

**후속:** PokeTree 게임의 새 main SHA 감지·스냅샷 갱신 검증, 브라우저-연구 시뮬레이션 장기 체크포인트 교차대조, 20레벨 이후 비용 후보·다수 난수 시드 병목 통계, 대규모 타입 에너지 숫자 연산과 고속 유입 정확성 검증. 원본 6게임 전체 인증0·엄격 자동밸런싱 적격0 유지.

---


> **현재 구현 상태의 단일 기준:** [실행 기능 인덱스](docs/current-capabilities.md) · [기계 판독 상태](docs/current-capabilities.json). 이 문서의 과거 PR/미완료 표기는 작성 당시 기록이며 현재 구현 여부의 근거가 아닙니다. 현재 PR의 CI·병합 여부는 GitHub에서 직접 확인합니다.

## 2026-12-16 최신: 환생 후 명목 생산률 복구·원본 근거 공백

[PR #283~#286 구현/검증/우선순위](docs/latest-rate-recovery-source-gap-handover-20261216.md). 새 대화에서는 최신 HEAD와 실제 10개 CI 결과 확인. 전체 원본 6게임 인증 0, 엄격 자동 밸런싱 적격 0. 실험은 미승인 사용자 게임을 변경하지 않음.

---

## 2026-12-16 최신: 전체기간 동등성·자동화 첫 4단계·환생 레벨 복구

[최신 구현·검증·제약·재현](docs/latest-full-horizon-automation-handover-20261216.md). 이전 PR 상태 표기는 해당 시점 기록이다. 원본 전체 동등성·엄격 자동밸런스 적격은 0 유지.

---

## 2026-12-15 최신: 환생 보존·회계 정합성·원본 초기화 비교

[**PR #272~#275 실구현, 증거 한계, 검증·병합 순서 및 재현 명령**](docs/latest-reset-accounting-handover-20261215.md)부터 확인한다. 오래된 PR 목록/미구현 스냅샷은 역사 기록이다. 검수 시 HEAD 기준 CI 10/10 확인. 전체 원본 게임 인증 0, 엄격 자동 밸런스 적격 0, 게임 코드 자동 수정 0.

---

## 2026-12-15 최신 연속 작업: 재화 원장·원본 체크포인트·종합 설계 대체 후보

[**PR #267~#270 구현·한계·재현 명령·병합 의존성**](docs/latest-currency-source-design-handover-20261215.md)이 최신 연결 문서다. 기존 PR·미완료 표기는 작성 당시 스냅샷이므로 실제 GitHub HEAD, 10개 체크 및 merged_at을 재조회한다. 전체 원본 게임 인증 0, 엄격 자동 밸런스 적격 0을 유지한다.

---



## 최신: 2026-12-15 드문 관측·원본 자동화 시계·콘텐츠 실사용 검증

[**새로운 PR #249~#260 기능·검증·순서·재현 명령 인수인계**](docs/latest-sparse-checkpoint-handover-20261215.md)를 먼저 읽는다. 과거 '미구현'과 PR 미병합 상태는 당시의 스냅샷이다. 원본 전 게임 인증0, 엄격 자동 밸런싱 적격0 유지.

---

## 2026-12-15 신규 후반 개발 재개: 원본 TPT 자동 Prestige·신규 콘텐츠 생성·동적 환생 보상

[PR #233~#243 인수인계·재현 예제·미지원/병합 주의사항](docs/latest-structural-design-handover-20261215.md) 참조. 상단 기존 스냅샷의 '미구현'은 작성 당시 상태이고 이번 구현을 무효화하지 않는다. 원본 전체 인증0·자동 밸런싱 적격0 유지.

---


## 2026-12-15 신규 구현 진행 (인수인계 최신 링크)

[PR #215~#229 기능별 구현·원본 근거·재현 명령·의존성 및 CI 병합 지침](docs/latest-growth-structure-engine-handover-20261215.md). 구현 PR #215~#224은 원본/합성 구분을 유지한 채 생성 및 기존 검증/병합을 진행했고, #225~#229는 실제 HEAD CI·병합 상태를 추가 확인해야 한다. 기존 E4/M3 범위제한 2구간/완전 원본 인증0/엄격 자동 밸런스 적격0 변동 없음. 장기 synthetic game-days는 현실 28일 엔딩 보정 근거가 아니다.
---

## 2026-12-15 현재 최종 개발 방향과 완료/미완료 분리

[최종 목표·원본 마이닝/검증 규칙](docs/whole-game-growth-design-objectives.md) · [아키텍처](docs/whole-game-designer-architecture.md) · [개발 단계 및 완료 기준](ROADMAP.md).

- **확정 목표:** 6개 실제 게임의 생산기·강화 공식·효과/해금뿐 아니라 자동화 해금·작동, 다음 레이어 진행, 환생/초기화·보존, 마일스톤·오프라인 규칙을 마이닝하고, 사용자 게임의 기존 수치/신규 콘텐츠 및 전체 엔딩 성장시간을 설계하는 범용 도구. 원본 모든 구매 시각 전수 재현은 제외, **핵심 전환점만 정밀 검증**.
- **실제 사용자 관측:** Shark Incremental의 첫 엔딩 현실 28일(방치·게임 종료 포함, 비최적 플레이). 게임 내부 시간·최적 클리어 시간과 동일시하지 않음.
- **완료된 기반:** TPT 초기 구간 한정 업그레이드 1~2개 추천, CE 원본 Money 일정 생산구간 95개 부분 대조, 6게임 원본 경제 기록 247개/내부 링크170개 감사. 기존 E4/M3 2구간이며 전체 원본게임 인증0/엄격 자동 밸런싱 적격0.
- **미완료 핵심:** 범용 자동화/레이어/마일스톤 신규 설계, 다중 리셋 보존 행렬, 수일~수주 안전 고속 경제 엔진, 능동/방치/오프라인 현실 시각 예측, 다중 콘텐츠 기여도 검증. 등록 원본 레코드와 실제 시뮬레이션 지원 규칙을 혼동하지 않음.
- **다음 실행:** [TASKS.md](TASKS.md) 최신 절 P1 실제 시스템 마이닝 → P2 범용 객체/상태전이 → P3 이벤트 기반 장기 시뮬레이터 → P4~P7 자동화/레이어/마일스톤 및 A/B/C 공동 설계. 아래 과거 보고서의 '다음 작업'은 당시 상태로만 보존.

---

## 2026-12-14 원본 Chromium 후속 검증 집계 원칙

[IMR Rank/Muscler 원본](games/imr/rank-muscler-dom-100s-summary.json), [DD 600초/1200초 원본](games/dd/fresh-miner-dragon-1200s-summary.json), [CE 프로그램 5정책 원본](games/ce/program-schedules-browser-summary.json), [AD 첫 차원 원본](games/ad/first-dimension-browser-summary.json)과 [4게임 16정책 원본 인덱스](growth-models/native-browser-policy-portfolio.json)를 추가 검증했다. [파레토 분석](growth-models/native-policy-frontiers.json), [DD 1200초 페이싱](growth-models/dd-native-1200s-pacing-ledger.json), [DD 600초 60초 단위 원본 시계열](games/dd/fresh-miner-dragon-60s-checkpoints.json)은 기존 원본의 2차 가공 또는 세부 표본이다. **중복된 정책과 동일 체크포인트를 총 마이닝 완료율로 더하지 않는다.**

상위 검증 등급은 별도 [범위 제한 E4/M3 인증 인덱스](growth-models/verified-m3-segments.json)의 정확히 2개(Shark 첫 s2, TPT 두 번째 Prestige). 기존 14개 제한 성장 구간·72정책·34비교쌍과 2,551 정규화 레코드·47 대표 수식은 유지한다. 현재 자동 밸런싱 적격0이며 전수 완성도는 산정 불가다.


## 2026-12-14 이번 턴 최종 인수인계 — PR #83·#84·#85·#86·#87 병합

- **전체 CI 8/8 확인 후 main 병합**: [#83 TPT 고정 GitHub 원본 첫 두 P E4/M3](https://github.com/ball7847/incrementalheesoo/pull/83) `6cafbafaed0e26b2d433c295a73741f04069afca`; [#84 Shark 원본 두 번째 Prestige 실제 UI](https://github.com/ball7847/incrementalheesoo/pull/84) `2d6ef2da765a225be372b687b24a51b6089e7def`; [#85 E4/M3 정확히 두 인증 구간 데이터베이스](https://github.com/ball7847/incrementalheesoo/pull/85) `108d58616c02f0ebc2af32d5d176ff823407aea4`; [#86 TPT 원본 save/load/reload/두 번째 P](https://github.com/ball7847/incrementalheesoo/pull/86) `827b52cd3e5a098b9c587daa5a40d2fcd858ab1c`; [#87 IMR 전체 원본 Chromium Rank 비교](https://github.com/ball7847/incrementalheesoo/pull/87) `2c51755ac3414757ce9246ee0041c00b5edbf3d2`. 모두 병합 완료, 미병합 PR #84/#87이라는 아래 이전 진행 기록은 역사적 상태이며 현재 유효하지 않음.
- **Shark 첫 두 Prestige 원본 결과**: 첫 UI 리셋6387.1 가상 게임초·Shard1 지급; 첫 Shard 즉시 p1 구매 시 +2105.7초에 두 번째 가능·+2105.8초 실제 UI 리셋, 누적 Shard2와 p1Lv1 유지. 첫 Shard 저축은 +3600초까지 다음 Prestige **미관측(null)**, 실제 소요를 추측하면 안 됨. [고정 JSON](games/shark/second-prestige-browser-summary.json) · [원본 보고서](reports/shark-second-prestige-source-native-20261214.md). 해당 두 회차 성장 실험은 정책·가상 시간 한정 M2, 별도 M3 인증이나 자동 밸런싱 적격 증가는 아님.
- **TPT 고정 GitHub 원본 검증**: 실제 Vue UI 첫 P·p11·두 번째 P 10.05/12.05초 및 p11 미구매 25초 내 미관측. 47개 참조 체크포인트로 범위 제한 E4/M3 인증. 원본 save/localStorage→5초 reload→10.05초 두 번째 P와 상태 보존까지 추가 실측. 오프라인 생산은 원본 설정으로 끄고 저장 복원만 검증. 공개 배포와 고정 GitHub index.html SHA 차이(13/14 동일) 명시.
- **IMR 새 브라우저 검증**: SHA46 고정 원본 새 시작 Chromium 20Hz 두 정책 90초씩, 첫 Rank 허용/원본 함수 reset 5.10초, 기존 VM5.05초보다 정확히 50ms 늦음. 방치 90초 Mass≈180, Rank1 정책 Mass≈84.9, Rank 정책의 최대 잔액 상대오차5%. [동결 요약](games/imr/first-rank-browser-90s-summary.json), [보고서](reports/imr-first-rank-original-chromium-20261214.md). 아직 실제 Rank DOM 버튼 클릭·저장·오프라인 미검증(M2).
- **확정 집계**: 조사대상6게임, 정규화2551·수식47, 기존 제한적14성장 구간·72정책·34비교쌍 **그대로 유지**. 독립 E4/M3 인증 **2개만**([검증 인덱스](growth-models/verified-m3-segments.json)); 전체게임 E4/M3=0, 엄격 자동 밸런싱 적격0. 인증 인덱스 재현 `python growth-models/verified_m3_catalog.py --check`.
- **다음 최우선**: IMR 실제 Rank UI·Muscler0/1/3/5 구매 정책과 후속 Rank, Shark 두 번째 Prestige p1 구매 지연/다른 Shard 강화·세 번째 리셋, TPT 오프라인 설정 켜고 저장/복귀 및 해당 보상 경계, CE 정상 Reboot/RP→Quantum, DD 초기 Gold→Alchemy/Platinum 실제 전체 원본 브라우저. 미검증 목표시간·정책 최적성·수익률을 단정하지 말 것.

## 2026-12-14 확정 신규 원본 2회차 Prestige / IMR 초기 경로

- **[Shark 실제 2회차 Prestige PR #84](https://github.com/ball7847/incrementalheesoo/pull/84) main 병합 완료** `2d6ef2da765a225be372b687b24a51b6089e7def`, HEAD 8개 CI 전부 성공. 공식56개 SHA 고정 원본, 각 정책 별도 새 Chromium에서 첫 Prestige UI6387.1초, 첫 Shard 저축은 그 뒤 3600초 내 두 번째 Prestige 미도달(`null`), 첫 Shard 즉시 p1 구매는 +2105.7초에 두 번째 가능,+2105.8초 UI 리셋까지 완료(전체8492.9초), 누적 Shard2개, p1 레벨1 유지. [JSON 요약](games/shark/second-prestige-browser-summary.json), [보고서](reports/shark-second-prestige-source-native-20261214.md). 캐시/가상10Hz 입력/단일 정책의 차이를 주의. 신규 독립 M3 인증 아님.
- **[IMR 전체 원본 Chromium 20Hz 첫 Rank PR #87](https://github.com/ball7847/incrementalheesoo/pull/87) 최신 CI/병합 대기**: 원본 SHA46개, 90초×방치/첫 Rank 두 정책, 새 게임 전체 브라우저 `loop` 실행. 첫 Rank 가능 및 원본 `RANKS.reset('rank')`은 5.10게임초로 이전 부분 VM 5.05초보다 정확히 0.05초 늦음. 방치90초 Mass179.99999999999406, 첫Rank 정책 Mass84.89999999999732. 방치 전체 체크포인트 원본 VM과 일치, 첫Rank 일부 Mass 최대 상대오차5%. [고정 요약](https://github.com/ball7847/incrementalheesoo/blob/mine/imr-fresh-browser-rank-90s/games/imr/first-rank-browser-90s-summary.json), 최초 전용 CI #49185017189 성공, 90개씩 source checkpoint 생성·동결. Rank는 실제 DOM 클릭이 아니라 **원본 함수 직접 호출**이므로 M2로 보수적 유지. 전체 HEAD CI 8/8과 main 병합 이후 본선 확정.
- **확정 레지스트리**: `growth-models/verified-m3-segments.json`은 공식 E4/M3 인증 Shark 첫s2와 TPT 첫 두 P **2개만** 기록한다. 이번 Shark 다음 Prestige와 IMR 초기 Rank 원본 실행은 별도 M2 경로 실험으로 관리, 기존 부분14구간/72정책/34비교쌍과 중복 합산 금지. 자동 밸런스 적격0.
- **다음 우선**: PR #87 남은 통합 CI `Four-game pinned runtime verification` 검사 후 8/8 성공 시 squash merge, GitHub 본선 README/인수인계 갱신. 후속은 IMR 실제 Rank DOM 버튼, Muscler 1/3/5 구매 정책 원본 전체 브라우저, Shark p1 재투자 시점 민감도, TPT 오프라인 보상과 저장 경계. 미검증 시스템 값을 임의 추론하지 않는다.

## 2026-12-14 IMR 원본 독립 브라우저와 새 진행

- **[PR #87](https://github.com/ball7847/incrementalheesoo/pull/87) IMR 공식 46파일 SHA 원본 Chromium 20Hz 첫 Rank + 방치**: 신선한 Mass0/Rank0에서 실제 원본 `loop()->updateTemp/updateHTML/calc`를 20Hz 가상 게임 시간90초 구동, 두 정책에서 각 90개 1초 체크포인트. 첫 Rank 가능/원본 함수 `RANKS.reset('rank')` 실행은 **5.10게임초**로 기존 부분 VM **5.05초보다 원본 1틱(50ms) 늦음**. 방치 최종 Mass179.99999999999406, Rank 정책84.89999999999732. 기존 부분 VM 대비 방치 전체 Mass/수익률 체크포인트 정확 일치, Rank 정책 최대 Mass 상대오차5%, Rank 초단위 상태 일치. 최초 Chromium CI #49185017189 성공, [실제 요약](https://github.com/ball7847/incrementalheesoo/blob/mine/imr-fresh-browser-rank-90s/games/imr/first-rank-browser-90s-summary.json) 고정·최신 회귀/공통 CI 및 병합 대기. **Rank 버튼은 직접 UI 클릭이 아니라 공식 원본 함수 호출**이며 M2/자동밸런스 false.
- **PR #84** 첫 Shard 저축/첫 p1 투자의 두 번째 Prestige 전체 original Chromium 최초 결과는 정확(2105.7/2105.8초 vs 3600초 내 미도달). 최신 엄격 회귀에서 대조 헬퍼 `rel`의 선언 순서 오류가 있었고, 이를 [헤드 커밋 `4fc754f`](https://github.com/ball7847/incrementalheesoo/pull/84/commits/4fc754f6b9e6bf7587dee82333cdd86b01b0f2ae)로 수정해 원본 재실행 중. 최초 원본 관측값은 수정하지 않았다. 전체 HEAD CI 8/8 전까지 main 병합 불가.
- **main 확정**: [TPT 저장/새로고침 #86](https://github.com/ball7847/incrementalheesoo/pull/86), [인증 E4/M3 구간 관리 #85](https://github.com/ball7847/incrementalheesoo/pull/85), [TPT 두 번째 P 원본 E4/M3 #83](https://github.com/ball7847/incrementalheesoo/pull/83) 병합 완료. 현재 두 구간만 공식 인증, 자동 밸런스 적격0.
- **다음**: #84 최신 전용+공통 CI 확인→실패 수정·재실행→병합. #87 IMR 원본 전용/공통 CI 확인→고정 비교수치 재검증→병합. 이후 IMR 실제 Rank DOM 버튼과 Muscler 투자까지 범위를 확장하고 추가 E4/M3 자격을 별도 심사. 기존 부분 14구간/72정책/34쌍에 IMR 실험 중복 합산 금지.

## 2026-12-14 최신 확정 상태 — 본선 인증과 진행 중 2회차 Prestige

- **[TPT #83](https://github.com/ball7847/incrementalheesoo/pull/83) 확정 병합** `6cafbafaed0e26b2d433c295a73741f04069afca`: 고정 원본 Chromium 실제 Vue P 노드/첫 Prestige/Begin p11/두 번째 Prestige UI, 원본 함수 참조와 **47개 체크포인트**, 10.05/12.05초 및 25초 미관측 기준선. TPT 배포 index.html과 고정 GitHub 원본 14개 파일 중 1개 SHA 불일치 공개.
- **[인증 인덱스 #85](https://github.com/ball7847/incrementalheesoo/pull/85) 전체 CI 8/8 성공·main 병합** `108d58616c02f0ebc2af32d5d176ff823407aea4`: `growth-models/verified-m3-segments.json`과 `python growth-models/verified_m3_catalog.py --check`; **범위 제한 E4/M3 2구간 (Shark 첫 s2·TPT 첫 두 P)**만 독립 관리. 이전 14 레거시 M2 부분 구간·72정책·34쌍은 별개, 자동 밸런싱 적격0 유지.
- **[TPT 저장 복귀 #86](https://github.com/ball7847/incrementalheesoo/pull/86) 전체 CI 8/8 성공·main 병합** `827b52cd3e5a098b9c587daa5a40d2fcd858ab1c`: 원본 UI 최초 P/p11 구매→5초(Points4.99999999999999) `save()`→localStorage→실제 새로고침과 원본 `load/fixSave`→복원 후 동일한 게임시각10.05초 실제 두 번째 P 리셋. `offlineProd`는 게임 `toggleOpt`로 비활성화해 **오프라인 생산 검증은 포함하지 않음**. 별도 M3 구간 수 증가 아님.
- **[Shark 두 번째 Prestige PR #84](https://github.com/ball7847/incrementalheesoo/pull/84) 원본 최초 CI 성공·최신 엄격 CI 및 병합 대기**: 공식 고정 SHA56 원본 게임 처음부터 각 정책 별도 Chromium. 첫 Prestige 가능 6387.0게임초·원본 UI 리셋6387.1초 공통. 이후 첫 Shard **저축 정책은 추가3600초 내 다음 Prestige 미도달(null)**, **p1 즉시 UI 구매는 추가2105.7초 다음 Prestige 가능, 2105.8초 원본 버튼 리셋 완료**(게임 전체8492.9초), p1레벨1 유지, 누적 Shard2개. 원본 최초 [CI #49182559792](https://github.com/ball7847/incrementalheesoo/actions/runs/49182559792) 성공·JSON 아티팩트16704239134·SHA `8b837b124df621ee3d8469e297cb15bd57b2dce919ae085b3079c1e581abb944`. [정량 동결 요약](https://github.com/ball7847/incrementalheesoo/blob/mine/shark-second-prestige-full-native/games/shark/second-prestige-browser-summary.json); HEAD CI 최종8/8 통과 전까지 본선 병합 금지. 두 정책은 실제 10Hz 가상 행동 예산, 사용자 평균/최적성 아님.
- **다음 실행**: #84 HEAD workflow `Shark native second Prestige browser` 및 8개 전체 CI 상태 점검→실패 로그로 정확히 수정→8/8 성공 시 PR head SHA를 고정해 squash merge. 병합 후 README·PROGRESS·HANDOVER의 PR 상태 업데이트. 이어 Shark 두 번째 Prestige 신선한 원본 경로의 p1 투자 시점/초기 저축 반례, TPT 오프라인 저장 복원, IMR 정상 원본 20Hz UI 구간을 별도 증거로 넓힐 것.

## 2026-12-14 원본 두 번째 Prestige·M3 인덱스·저장 복귀 연장

- **최신 확정 본선**: [TPT 첫 두 Prestige E4/M3 #83](https://github.com/ball7847/incrementalheesoo/pull/83) HEAD CI 8/8 성공, main squash `6cafbafaed0e26b2d433c295a73741f04069afca`. 원본 GitHub 고정 소스 `cec9198`, 신선한 Points10부터 실제 Vue P 노드·첫 Prestige·p11·두 번째 Prestige 화면 버튼, 원본 함수 직접 호출 참조와 총 **47개 체크포인트 대조**. p11 즉시 구매 둘째 P 10.05초, 2초 지연12.05초, 미구매25초 내 미도달. 배포/고정 원본 index.html SHA 차이 별도 제한. 공식 범위 제한 E4/M3 구간 **2개(Shark 첫s2, TPT 첫 두 Prestige)**, 자동 밸런스 적격 **0개**.
- **[PR #84](https://github.com/ball7847/incrementalheesoo/pull/84) Shark 2회차 실제 UI 재현·병합 대기**: 원본 SHA 일치56개, 2개 독립 fresh Chromium 정책 전부 첫 P 6387.1 게임초. 그 뒤 **첫 Shard 저축은 3600초 내 다음 Prestige 미관측(null)**, **첫 Shard로 p1 구매 시 +2105.7초에 두 번째 Prestige 가능, +2105.8초 원본 버튼 리셋 성공**, 총 게임시각8492.9초, 누적 Shard 획득2개 및 p1 유지. 최초 source CI #49182559792 성공. 원본 JSON 아티팩트16704239134, SHA `8b837b124df621ee3d8469e297cb15bd57b2dce919ae085b3079c1e581abb944`. 동결 [요약](https://github.com/ball7847/incrementalheesoo/blob/mine/shark-second-prestige-full-native/games/shark/second-prestige-browser-summary.json)·새 회귀 CI/병합 대기. 기존 M2 부분 VM 두 번째 Prestige1238.3초와 **정책/시계 달라 서로 동일시 금지**.
- **[PR #85](https://github.com/ball7847/incrementalheesoo/pull/85) 검증된 M3 성장 구간 독립 DB/CLI**: Shark1+TPT1의 E4/M3 정확히 2개만 source JSON→`growth-models/verified-m3-segments.json`으로 추출. 결측 `null`, E/M·SHA 근거·배포 차이, 게임 간 통화 비교 금지/자동 밸런스 적격0 명시; Python 회귀와 전용 CI 성공, 전체 CI 및 병합 대기. [검증 CLI](https://github.com/ball7847/incrementalheesoo/blob/mine/verified-m3-segment-catalog/growth-models/verified_m3_catalog.py) `--check [--game shark|tpt]`.
- **[PR #86](https://github.com/ball7847/incrementalheesoo/pull/86) TPT 원본 저장/불러오기**: 신선한 원본 UI 첫 Prestige→p11 후 5초 Points4.99999999999999에서 `save()`→localStorage→실제 페이지 reload→원본 load/fixSave, 저장 전후 완전 일치. 이어 게임초10.05에 실제 두 번째 Prestige UI 성공, p11 유지. 최초 전용 CI #49183151050 성공. **원본 `toggleOpt('offlineProd')`로 오프라인 생산 꺼서 복원만 검증**, 오프라인 보상 검증으로 해석 금지. 동결 [요약](https://github.com/ball7847/incrementalheesoo/blob/mine/tpt-source-save-reload-second-p/games/tpt/tpt-save-reload-two-prestige-summary.json); 최신 CI/병합 대기.
- **운영 수칙**: 사용자 게임 자동 수치 생성/반영 금지, 기존 6게임·14개 레거시 부분 모델 구간·72정책·34쌍·2,551 레코드·47 수식에 새 실험/인증 구간을 **중복 합산하지 않음**. M3 인증과 자동 수치 밸런스 준비도는 별개.
- **바로 다음**: PR #85/#86 최신 전체 CI 8/8 확인 후 squash 병합, PR #84 원본 두 번째 Prestige 전체 CI 확인→실패 수정·다시 검증·병합; Github 본선 README/진행표 최신화. 이후 Shark 두 번째 Prestige의 p1 구매 시점 민감도·다른 Shard 강화 및 TPT 오프라인 저장 복원은 **별도 출처 인증**으로 다룬다.

## 2026-12-11 자정 전후 원본 UI 구간 인증과 환생 투자 후속

- **이번 작업 main 병합 및 전체 CI 8/8 성공**: [TPT 원본 Chromium 첫 P/p11 원본 함수 #79](https://github.com/ball7847/incrementalheesoo/pull/79), squash `a65bd607b63c7ad22ce42fb5de2d4a11617af751`; [TPT 원본 Vue UI 2회 Prestige #82](https://github.com/ball7847/incrementalheesoo/pull/82), squash `b15eae3e7bef7e982a1c6f6de8b73b759d9ec68e`. 고정 공식 GitHub cec9198 소스의 배포 HTML만 SHA 불일치(14개 중 13개 일치). 정상 시작 Points10부터 P 노드·첫 Prestige·Begin(p11)·두 번째 Prestige를 화면 클릭. 즉시 구매 두 번째 P 10.05게임초, 2초 늦게 사면12.05초, p11 안 사면25초 내 미도달(null). 실제 UI reset 후 Points0/P1. [브라우저 재현](games/tpt/tpt-native-ui-prestige.cjs) · [동결 결과](games/tpt/tpt-native-ui-two-prestige-summary.json).
- **[PR #83](https://github.com/ball7847/incrementalheesoo/pull/83) 미병합**: TPT 첫 두 Prestige 단일 구간 E4/M3 자격 인증. 독립 동일 고정 원본 Chromium 함수 호출 참조와 실제 Vue UI를 새로 재생해 두 정책+미구매 기준선의 **47개 공통 1초 체크포인트 완전 일치**, 구매/리셋/시간·원본 50ms 지연 재검증. 최초 전용 CI 및 엄격 --check 전용 CI 성공, **전체 8 워크플로 통과 및 main 병합 전에는 공식 M3 추가 집계 금지**. 공개 배포 HTML 바이트 동등성 미확인, 공식 GitHub 고정 버전에만 E4/M3 적용; 사람 실제 시간/저장·오프라인 미검증. [인증 증거](https://github.com/ball7847/incrementalheesoo/blob/mine/tpt-scoped-m3-source-ui/growth-models/tpt-scoped-two-prestige-m3-evidence.json).
- **[PR #81](https://github.com/ball7847/incrementalheesoo/pull/81) 미병합**: Shark 공식 56SHA 고정 원본 Chromium 정책별 새 게임2회→첫 Prestige UI 리셋6387.1초→120초 계속 구매. Shard 저축 누적Fish363319, Fish/s9920 vs p1에 1Shard 투자 누적Fish6704885.4, Fish/s107136(각각18.4545배/10.8배). 2×12=24개 10초 체크포인트·원본 실행 아티팩트16533747777 고정. 캐시 갱신 후 6387.2초 p1 실제 버튼 구입. 최초 전용 CI 성공; 최신 엄격 회귀에서 누락된 `prestigeReady`·`resetAt` 동결 필드 보강 후 CI 재실행 진행 중. 최신 전용 및 8개 전체 CI 통과 확인 전 main 병합 금지. [기계 판독 결과](https://github.com/ball7847/incrementalheesoo/blob/mine/shark-post-prestige-p1-investment/games/shark/post-prestige-p1-120s-summary.json).
- **정확도 주의**: TPT 원본 `updateTemp()`→`gameLoop()` 캐시 타이밍 때문에 기존 M2 부분 VM 10/12초 대비 실제 UI는 10.05/12.05초. Shark 첫 Prestige 직후 `tmp.currency_gain.fish`의 이전캐시는 다음 원본 루프에서만 갱신; p1 자체 직접 배율과 120초 후 재투자 누적 생산률 10.8배는 구분.
- **승격/개수**: 현재 main은 공식 **첫s2 Shark 단일 E4/M3 성장 구간1개**, 엄격 자동 밸런싱 적격0. TPT #83 성공·병합 시에만 고정 GitHub 소스 TPT 첫 두 Prestige 1구간을 추가 인증할 수 있다. 기존 6게임·14레거시 부분 구간·72정책·34쌍·2,551정규화·47수식은 별도로 중복 합산 금지.
- **다음**: #83 및 #81 HEAD 전체 CI 재확인→실패 시 원인 수정, 성공 시 main squash 병합→README/PROGRESS/HANDOVER 현재집계 갱신. 이어서 첫 Prestige 후 Shark p1 120초→2회차 Prestige, TPT 독립 배포 HTML 재현 및 더 높은 계층, CE Quantum 정상 RP/Reset, DD Platinum·Alchemy 정상 루프 연결.

## 2026-12-11 최신 검증 재개 — 첫 Prestige 리셋 본선 및 TPT 원본 브라우저 비교

- **main 병합 완료 + 전체 CI 성공**: [Shark 첫 s2 E4/M3 단일 구간 #74](https://github.com/ball7847/incrementalheesoo/pull/74) `4c2769e`; [첫 Prestige 3600초 미도달 기준 #75](https://github.com/ball7847/incrementalheesoo/pull/75) `8cb5e15`; [첫 Prestige 6387.0초 도달·6387.1초 실제 DOM 리셋 #76](https://github.com/ball7847/incrementalheesoo/pull/76) `8a6e1cb`; [3게임 투자 패턴 4개 #77](https://github.com/ball7847/incrementalheesoo/pull/77) `c78e372`; [600초 간격 원본 10 체크포인트 #80](https://github.com/ball7847/incrementalheesoo/pull/80) `b33e3a4`. 각 해당 PR 헤드의 8개 CI 워크플로 성공 후 병합.
- **Shark 정상 첫 Prestige**: 원본 `RESETS.prestige.require = (totalFish>=1e36)`; 10Hz 동작 기회로 Shark 레벨/s1/s2/s3 재투자 시 첫 조건 6387.0 **가상 게임초**, `curr-top-0-btn` 및 원본 확인 팝업으로 실제 리셋6387.1초. Shard 0→1, Prestige 횟수0→1, feature0→1, Shark Level19→0, Fish1/누적0으로 리셋. [고정 자료](games/shark/first-prestige-7200-dom-reset-summary.json) · [보고서](reports/shark-first-prestige-7200-dom-reset-20261211.md). **즉시 리셋 직후 `tmp.fishRate`는 갱신 전 캐시**이므로 리셋 후 생산률로 해석하면 안 된다. 사람 실제 시간/전체 전략 최적성 아님.
- **Shark 원본 성장 페이싱**: [10개 600초 실제 체크포인트](games/shark/first-prestige-7200-pacing-checkpoints.json)와 [재실행 회귀 검사](growth-models/verify_shark_prestige_600s.cjs). 3600→5400초 Fish/s ≈1.071배(완만), 5400→6000초 ≈1704.97배(급증). 원본 전체 구매 상태와 함께 기록하지만 어느 단일 강화가 원인인지 분리하지 않았다. [보고서](reports/shark-first-prestige-600s-pacing-20261211.md).
- **설계 패턴 추가4**: [기계 판독 원본 투자 인덱스](growth-models/investment-evidence-extension.json) 및 `python growth-models/build_investment_patterns.py --check`: Shark E4/M3 초기 s1 투자/미투자, CE E3/M2 Qubit 강화31 조기/지연, DD E2/M1 Platinum 해금 문턱·일괄 구매 차이. 6게임 기존6패턴을 교체하거나 14성장 구간/72정책/34비교쌍을 중복 합산하지 않는다.
- **[TPT PR #79](https://github.com/ball7847/incrementalheesoo/pull/79) 최신 전체 CI/병합 대기**: 고정 원본 GitHub HTML vs 배포 HTML `index.html` 해시만 차이, 13/14 원본 파일 매치. 공식 시작 Points10→원본 `doReset('p')`/p11 구매→50ms 전체 Chromium 루프에서 두 번째 Prestige **가능** 10.05초(즉시)/12.05초(2초 지연), p11 안 사면 25초 내 미도달. 기존 격리 VM 10/12초보다 정확히 **한 50ms tick 지연**. 실제 Points10.000000000000007에도 캐시 `canReset=false`: 원본 `updateTemp()`→`gameLoop()` 갱신 순서 경계. [원본 브라우저 보고서](https://github.com/ball7847/incrementalheesoo/blob/mine/tpt-fresh-browser-first-p11/reports/tpt-first-p11-original-chromium-20261211.md), [원본 스냅샷](https://github.com/ball7847/incrementalheesoo/blob/mine/tpt-fresh-browser-first-p11/games/tpt/first-p11-browser-summary.json). 구매/리셋 직접 원본 함수 호출이며 UI 버튼은 미검증(M2 한정).
- **기준 현황**: 6게임 정규화2,551/수식47/기존14구간·72정책·34비교쌍 유지. **범위 제한 독립 정상 시작 E4/M3 인증1개 (Shark 처음→첫s2)**, 기타 시퀀스 인증 별도. **엄격 자동 밸런스 적격0**, 사용자 신규 게임 수치 임의 반영 금지. PR #78은 상위 PR squash에 따른 diff 중복을 피하려고 #80으로 최신 main 재구성 후 병합 없이 종료.
- **다음**: TPT #79 전용/전체 CI 확인→기존 시작 해시 차이를 계속 기록하고 실패 수정→성공 시 main 병합. Shark Prestige 직후 실제 다음 tick 생산/Prestige Shard p1 투자와 두 번째 Prestige, DD Alchemy 정상 생산 및 CE Reboot/RP 실조달 경로의 독립 원본 검증으로 확장.

## 2026-12-11 23시대 검증 최신화 — 최초 구간 E4/M3 및 후속 Prestige 미관측

- **최초 범위 제한 E4/M3 검증 성공/본선 병합**: [Shark 첫 s2 PR #74](https://github.com/ball7847/incrementalheesoo/pull/74), squash `4c2769e130c07e336630c558849a28bd83ca2078`. 실제 Chromium 원본 SHA-256 56개·fresh initial state·게임 loop+DOM 구매, 320초 10Hz 행동 첫 s2=188.2초, 무투자 320초 미도달(null). 원본 VM 33개 체크포인트 최대 상대오차4.350209e-14, 30Hz cadence 교차검증. 자동 인증기 `growth-models/certify_shark_first_s2.cjs --check`에 **실행 당시 새 라이브 Chromium 결과** 필수. 기계 판독 인증 `growth-models/shark-first-s2-m3-evidence.json`. M3는 **첫 s2 단일 구간 1개만**, 게임 전체/첫 Prestige/실제 사람 벽시계/저장·오프라인의 M3 인증이 아니다. 엄격 자동밸런스 적격0 유지.
- **Shark 정책 3개 독립 브라우저 추가 [PR #73](https://github.com/ball7847/incrementalheesoo/pull/73) 병합**: s1 구매 중단120초→첫 s2 188.2초; 중단240초→284.2초; s1 계속 구매→320초 내 s2 미도달. 33 체크포인트 기준 오차1e-8 이내. 각 정책은 같은 fresh start/10Hz 입력 예산·가상 게임 시간.
- **[PR #75](https://github.com/ball7847/incrementalheesoo/pull/75) CI/병합 검증 대기**: Shark fresh Chromium 10Hz 정책 2개×최대3,600초, 공식 Prestige 원본 요구 `player.total_fish.gte(1e36)`. 기존 s1중단 정책 누적 Fish3.7429498413750305e11, 지속 재투자 정책3.815311172757596e32; **양쪽 다 Prestige 최초 가능 상태는 3,600초 내 미관측(null)**. 실측 [CI #48796928463](https://github.com/ball7847/incrementalheesoo/actions/runs/48796928463) 성공, 고정 증거 `games/shark/first-prestige-browser-3600s-summary.json` 및 1e-8 회귀 게이트. 첫 Prestige 실제 도달 시각을 3,600초로 단정하지 말 것.
- **[PR #76](https://github.com/ball7847/incrementalheesoo/pull/76) 7,200초 검증 진행**: #75 브랜치 기반 스택 PR. 10Hz 지속재투자 단일 fresh Chromium 원본 경로를 7,200초까지 연장. 실제 `curr-top-0-btn` 클릭, 원본 확인 팝업 버튼 클릭, Shards/원본 reset field/feature 변경 검증. 결과 확인 전 첫 Prestige 시간·리셋 보상 불확실. #75 병합 후 PR base를 main으로 변경하여 검증·병합.
- **[PR #77](https://github.com/ball7847/incrementalheesoo/pull/77) 4개 원본 투자패턴 확장**: Shark E4/M3, CE Upgrade31 E3/M2, DD Platinum 지급 E2/M1, DD 일괄/개별 구매 차이 E2/M1. `growth-models/build_investment_patterns.py --check` 및 `growth-models/investment-evidence-extension.json`; 최초 생성 CI 성공, 최신 고정 비교 및 공통 회귀 검증·병합 대기. 게임 간 화폐 직접 비교/자동 입력 금지.
- **집계 주의**: 기존 레지스트리 6게임·14성장 구간·72정책·34정책쌍·2,551정규화·47공식은 현재 신규 실험/패턴과 중복 합산하지 않음. **범위 제한 원본 정상 시작 M3 구간 인증 1**, 엄격 자동 밸런싱 적격 **0**.
- **다음 우선**: PR #75/#76/#77 최신 CI 확인→원본 결과 고정·실패 수정→차례로 병합; 첫 Prestige 도달+원본 UI 리셋 경로 검증, 6게임 다른 정상 초기·중기 구간 발굴. 최초 이벤트 미관측은 `null` 및 `censor_horizon_seconds` 유지.

## 2026-12-11 최신 상태: Shark 첫 s2 정책·브라우저 검증 main 병합, 후속 PR

- **main 병합 완료**: [Shark PR #67](https://github.com/ball7847/incrementalheesoo/pull/67) 공식 Chromium 10/30Hz 초기320초 독립 교차검증; [CE PR #68](https://github.com/ball7847/incrementalheesoo/pull/68) Quantum 후 60초 원본 Qubit 획득; [Shark PR #70](https://github.com/ball7847/incrementalheesoo/pull/70) 동일 초기 상태 s1 투자와 미투자 비교, squash SHA `1af66af8c24ac7c7348cac26c168286816362ecf`. PR #70 모든 CI 8/8 통과 후 병합.
- **Shark #70 정량**: 320초 투자 정책 첫 s2 188.2초, s1 안 사면 같은 시간 내 s2 미도달(null). Fish 잔액 993166152.3964871 vs 16692.199999999695 (59,498.82배), Fish/s 10983113.999999968 vs 159.99999999999991 (68,644.46배). 이는 가상 10Hz 행동 예산의 원본 Chromium 결과이며 모든 플레이/최적 정책을 나타내지 않음.
- [PR #69](https://github.com/ball7847/incrementalheesoo/pull/69): DD 원본 Alchemy/Platinum 43개 경계 + 5개 MaxAll 게이트 비교, 전용 CI 성공/동결, 대형 4게임 매트릭스 전체 통과를 확인한 후 병합. 오래된 충돌 PR #45는 #69 이관 후 병합 없이 종료.
- [PR #71](https://github.com/ball7847/incrementalheesoo/pull/71): CE Upgrade31 원본 직접 구매 vs 보류 6개 60초 정책, 10Hz에서 Qubit 누적/가용 저축5/5, 2개 즉시구매9/7, 5개 지연구매8/6. 최초 전용 CI 성공, 정확한 스냅샷 및 현재 전체 CI 확인 후 병합.
- [PR #72](https://github.com/ball7847/incrementalheesoo/pull/72): DD 업데이트 원본 Platinum 산출 수식 + 실제 전환 20조건. Gold2천만/Fire6레벨0~3 때 24/72/128/202 Platinum 지급, Gold0, 쿨다운3. 전용 CI 최초 성공, 엄격 회귀 전용/공통 CI 확인 후 병합.
- [PR #73](https://github.com/ball7847/incrementalheesoo/pull/73): Shark 추가 공식 Chromium VM 정책 교차검증, `s1-forever`는 320초 s2 미도달, `s1-stop240-s2once`는 284.2초 첫s2; 기존 VM과 33 체크포인트 1e-8 이내 상태 일치. [CI 원본 브라우저 실행](https://github.com/ball7847/incrementalheesoo/actions/runs/48794915998) 성공, 공통 전체 CI 확인 후 병합.
- **다음 우선**: 열린 PR #69/#71/#72/#73 각 최신 SHA의 워크플로 완료 여부 확인, 실패 시 수정/성공 시 main 병합; 1개 첫s2 M3 가능성 체크리스트 심사(성장 구간 한정, 타임스케일/동작범위/미검증 분기 기록), 이어 첫 Prestige 정상 독립 구간. 기존 6게임·14구간·72정책·34정책 비교 수는 별도 미등록 실험을 합산하지 않고 보존, 자동 밸런스 적격0 유지.

## 2026-12-11 최신 메인 병합 및 미완료 원본 브라우저 비교

- [PR #67](https://github.com/ball7847/incrementalheesoo/pull/67) **main 병합**: 공식 Shark 원본 HTML을 독립 Chromium에 SHA-256 56개 고정해 시작 상태부터 원본 `loop()`, DOM 구매를 가상 10/30Hz 시계로 실행. 10Hz 기존 VM 33 체크포인트 상태 불일치0, 최대 Fish 상대오차4.35e-14, 첫 s2 188.2초, 320초 레벨9/s1 61/s2 1. 새 `--check` 성격의 실패 게이트 포함. 실제 벽시계 유저 평균을 주장하지 않는다.
- [PR #68](https://github.com/ball7847/incrementalheesoo/pull/68) **main 병합**: CE 1.1.37 원본 `quantum()` 후 60초 `calcAll()` 6궤적(10/30Hz)에서 Lab0/1/3 상태의 60초 Qubit 0/5/12를 관측. `games/ce/quantum-accrual-summary.json` 전체 사건/상태, [보고서](reports/ce-quantum-accrual-20261211.md). Money/RP 조건부 주입, M2 유지.
- [PR #69](https://github.com/ball7847/incrementalheesoo/pull/69) **CI·병합 대기**: DD Alchemy/Platinum 43개의 가격·해금·변환·상한 원본 함수 격리 호출과 Platinum7 개별 vs max-all 5개의 원본 조건 차이. CI 원본 관측 성공·고정 JSON 기록, 전체 공통 검증 완료 전 합산·완료 선언 금지.
- [PR #70](https://github.com/ball7847/incrementalheesoo/pull/70) **CI·병합 대기**: Shark 동일 출발 상태·10Hz 행동 정책, s1 투자 시 첫 s2 188.2초 vs s1 미투자 시 320초 내 미도달. 320초 Fish 잔액 993166152.3964871 vs 16692.199999999695. 새 브라우저 동결 스냅샷 재검증 중. 목표 미도달 시간은 null 유지.
- 기존 레지스트리 **6게임·14구간·72정책·34쌍**, 정규화 **2,551**, 수식 **47** 변화 없음. 별도 실험 중복 합산 금지. 정상 브라우저 구간 증거는 강화됐으나 검증 범위를 엄격히 제한하며 **M3 최종 인증/자동밸런스 적격0**. 다음 우선은 미병합 PR CI 종료·수정/병합, Shark M3 기준 심사, CE Reboot/RP 정상 수급, DD Alchemy/Platinum 정상 경로, AD/TPT 독립 원본 참조.
 
## 2026-12-11 원본 성장·리셋 인과 분석 및 6게임 설계 인덱스 (현재 재개 지점)

- **병합 완료**: [IMR 20Hz 실제 잔액 회수 PR #61](https://github.com/ball7847/incrementalheesoo/pull/61), [CE Quantum→Qubit/s PR #62](https://github.com/ball7847/incrementalheesoo/pull/62), [DD Stage3 구매/보류·순수 배율 PR #63](https://github.com/ball7847/incrementalheesoo/pull/63), [AD Boost·Galaxy 원본 요청/리셋 PR #64](https://github.com/ball7847/incrementalheesoo/pull/64), [TPT Decimal 임계 한 틱 지연 PR #65](https://github.com/ball7847/incrementalheesoo/pull/65). 각 병합은 해당 HEAD 전체 CI 검증 후 수행.
- **6게임 공통 설계 패턴**: [PR #66](https://github.com/ball7847/incrementalheesoo/pull/66)의 [기계 판독 인덱스](growth-models/design-pattern-evidence.json)와 [사용 지침](reports/cross-game-design-patterns-20261211.md). `python growth-models/build_design_pattern_index.py --check`, `python -m unittest discover -s tests -p test_design_pattern_index.py -v`. PR #66의 실제 병합 여부는 GitHub에서 확인하고 인수인계 상태를 갱신해야 한다.
- **Shark**: p1 첫 투자 대비 저축의 다음 Prestige는 1238.3초 vs 3052.4초(주기 약59.43% 단축). [원본 회복 실험](reports/shark-prestige-native-recovery-20261211.md).
- **CE**: 조건부 `quantum()` 지급 Lab1/3에서 Qubit/s 7.2 vs 19363.21647(약2689.34배). 같은 Lab을 고정하면 Quantum36 직접 Qubit/s 효과는 1배. [원본 보상·함수 실행](reports/ce-quantum-postreset-speed-20261211.md).
- **DD**: [Stage3 보류 대조](reports/dd-stage3-suffix-counterfactual-20261211.md), 순수 단계 변수 Fire/s 정확히100배, 추가 3600초 투자 연쇄를 포함한 Fire/s는 약101.275배, Gold 잔액은 구매 보류 시 약9941.11억 높음. 이전 부분 모델 체크포인트 복원 M2, 순수 단계 함수는 E2/M1.
- **IMR**: [20Hz 정책 5개](reports/imr-muscler-20hz-payback-20261211.md)의 최고 Mass 잔액 정책은 시간에 따라 0→1→2→3→5회로 역전, 3회 대비 5회 구매 완결 이후 첫 회수는85.80초. 정상 브라우저·모든 정책의 최적성 증명 아님.
- **TPT**: [원본 Decimal 반복 적립](reports/tpt-p11-decimal-grid-boundary-20261211.md)에서 0.1초×100회 = 9.99999999999998 Points, 요구량10 미충족→101틱에 둘째 P. 0.05/0.5초 조건의 10초 도달과 교차 대조.
- **AD**: [원본 `requestDimensionBoost/requestGalaxyReset` 및 `softReset/galaxyReset` 일부 결합](reports/ad-boost-galaxy-native-reset-20261211.md). 첫 Boost 4차원20개, Galaxy 8차원80개, Galaxy가 기존 Boost4→0; 외부 `AntimatterDimensions.reset`·Currency는 중립 스텁.
- **수준/개수**: 기존 6게임·14구간·72정책·34쌍·정규화2551·수식47은 유지. 이 뒤의 추가 원본 함수/부분 VM 실험 및 6개 파생 패턴을 중복 합산하지 않는다. 독립 정상 브라우저/원본 참조 성장 경로 **M3=0**, 엄격한 자동 밸런싱 적격 **0** 유지.
- **다음 최우선**: (1) 게임 1개 초기부터 독립 정상 브라우저 참조를 확보해 M3 필요조건 충족, (2) CE Reboot/RP 실제 조달→Quantum, (3) DD Alchemy/Platinum 정상 경로, (4) AD 차원1~8 구매→Boost/Galaxy 실제 시간, (5) TPT UI/전체 tick과 p11 0.1초 경계 대조. E2/E3 격리 함수 호출을 정상 성장 시간으로 승격하지 않는다.


## 2026-12-11 DD Stage3 구매 대비 보류 (PR #63)

- [DD 원본 48시간 Stage3 경로 118800초 체크포인트에서 3600초 재생](reports/dd-stage3-suffix-counterfactual-20261211.md) · [고정 결과](games/dd/stage3-suffix-counterfactual-samples.json) · `node --expose-internals games/dd/stage3-suffix-counterfactual-probe.cjs --check`.
- 동일 Gold/Fire/강화·원본 구매 정책에서 **Stage3 즉시 구매 vs Gold 1조 지출 보류**. 구매 정책 119709초 Stage3 원본 구매/잔액, 120600/122400초 원본 정기 상태 전체 일치. 보류 정책은 Stage2·Gold 보유를 지속한다.
- 122400초 Fire/s 구매 206579326 대 보류 2039794(약101.27배), Gold/s 약1.312배, Gold 잔액 구매351.3억 vs 보류1조292.4억. 리셋/구매 효과와 유동성 기회비용을 분리해 보되 Stage3 단독 효과와 연쇄 구매 효과는 아직 분리하지 못함.
- 이 후속은 이전 **주입된 부분 모델** 체크포인트를 복원한 원본 함수 실험, M2/E3. 실제 브라우저 초기부터의 정상 Stage3 도달 증거/M3/자동 밸런스 인증 아님. 기존 14구간·72정책에 중복 합산 금지.
- 다음: Stage3 구매 직후 150ms 원본 캐시 업데이트에서 순수 Dragon 단계 ×100 가속과 Fire 강화 연쇄 투자를 분리, Alchemy/Platinum/초기 정상 경로와 브라우저 독립 참조 확보.


## 2026-12-11 성장 모델 근거 확대: DD Stage3·AD Galaxy·CE Quantum·목표시간 선택기

- [DD Stage2→Stage3 소스 원본 48시간](reports/dd-stage3-48h-native-20261211.md): 주입 성체 Dragon 출발 이후 119,709초(33시간15분9초) **실제 Gold1조 차감·Stage3 전이**. 기존 [Stage2 16시간](reports/dd-stage3-16h-native-20261211.md)의 32개 겹침 체크포인트와 모든 구매 이벤트 deepEqual. Fire1=true/Fire2·4·5 정책, 절대 누적 134,109초는 앞선 축소 모형 4시간을 포함. 정상 플레이 시작 아님(M2).
- [AD 실제 DimBoost/Galaxy 원본 요구량](reports/ad-boost-galaxy-native-gates-20261211.md): [PR #56](https://github.com/ball7847/incrementalheesoo/pull/56) 병합, 10조건×11 Boost/11 Galaxy×3 경계 = **660개 원본 getter 판정**, 첫 Boost 4차원20·첫 Galaxy 8차원80, 100 Distant/800 Remote. 격리 상태 E2/M1.
- [CE Quantum 이중 재화 경계](reports/ce-quantum-two-currency-gates-20261211.md): [PR #58](https://github.com/ball7847/incrementalheesoo/pull/58) 병합, 128개 주입 Money/RP/q36 조건. Money1e100/RP1e11에서 Lab1; q36+Money1e120/RP1e13에서 Lab3. 정상 수급 경로는 미검증.
- [CE 실제 Quantum 보상/리셋 원본 호출](reports/ce-quantum-native-reset-20261211.md): [PR #59](https://github.com/ball7847/incrementalheesoo/pull/59) 병합. 원본 `quantumReset()`은 Money·RP만 0, Lab0. 실제 `quantum()`은 Lab1/3 지급하고 재화 초기화, 보유 q36 보존. 주입 정상조건 E3/M2, 실제 도달 시간 미검증.
- [원본 관측 Prestige 목표시간 조회기](reports/native-prestige-time-selector-20261211.md): [PR #60](https://github.com/ball7847/incrementalheesoo/pull/60) 병합. `python growth-models/native_prestige_time_selector.py --segment shark-first-prestige --deadline 3600` 및 TPT 두 번째 P 조건만 조회. 사용자 게임 자동 수치 생성/비관측 외삽 금지.
- DD Stage3도 아직 M2이며 E4·M3 및 기존 `numeric_simulation_ready` 게이트 통과 **0개 유지**. 후속 핵심: DD Alchemy·Platinum/초기 정상 진입, AD 1~8차원 구매→Galaxy 실시간 원본 경로, CE 실제 RP 수급→Quantum, IMR 다음 Rank/소프트캡, TPT 브라우저 정상 틱.
- [IMR 20Hz 매 틱 정확 잔액 역전 비교 PR #61](https://github.com/ball7847/incrementalheesoo/pull/61)은 8개 CI 전체 통과 후 main 병합 완료. 상세 수치는 원본 실험 보고서에서 확인할 것. 기존 14구간·72정책 및 정규화2,551·대표 수식47에 별도 실험을 중복 합산하지 않는다.


## 2026-12-11 Shark/TPT/IMR 마이닝 통합 재개 지점

- **main 병합 완료**: [Shark 첫 Prestige·첫 리셋 및 두 번째 Prestige PR #51](https://github.com/ball7847/incrementalheesoo/pull/51), [IMR 180초 7정책 원본 실행 PR #53](https://github.com/ball7847/incrementalheesoo/pull/53), [TPT 3시계 초기 P→p11 비교 PR #54](https://github.com/ball7847/incrementalheesoo/pull/54). 각 PR은 최신 HEAD 기준 공통 검증과 전용 CI 통과 뒤 병합했다.
- Shark: 10Hz **첫 Prestige 조건 3052.4초**(상한600 정책), p1 소비 시 다음 Prestige **1238.3초** vs 첫 Shard 저축 **3052.4초**. [원본 VM 리셋·회복 보고서](reports/shark-prestige-native-recovery-20261211.md). 고정 tick vs 캐시 생략 비교와 Decimal 수치 오차 허용치 1e-8을 구분하라.
- IMR: 기존 90초 5정책과 원본 이벤트·체크포인트 동일성을 검증하고 **180초 7정책**을 새로 고정했다. Muscler 0/1/2/3/5 중 같은 Rank 조건에서 180초 Mass 최고 잔액은 5회 **788.125**. [원본 180초 보고서](reports/imr-rank-muscler-180s-20261211.md).
- TPT: 원본 p11 5정책을 0.05/0.1/0.5초 가상 틱으로 재실행, 둘째 P 10/12/15초 대비 0.1초 틱에 10.1/12.1/15.1초를 관측. [시계 민감도 보고서](reports/tpt-p11-clock-sensitivity-20261211.md).
- IMR 파생 정책 [PR #52](https://github.com/ball7847/incrementalheesoo/pull/52)의 [목표 시각 잔액 경계](reports/imr-muscler-horizon-frontier-20261211.md): 같은 첫 Rank5.05초 정책 3개에 한해 1~25초 미구매→26~45초 1회→46~90초 3회가 최고 잔액; 1초 체크포인트 재분석으로 **신규 원본 실행이 아니다**. `node games/imr/muscler-horizon-frontier.cjs --check`로 재생한다.
- **모두 제한적 원본 VM 정책/파생 M2 자료**이며 독립 정상 브라우저 참조/M3 또는 엄격한 자동 밸런스 적격은 여전히 0. 기존 6게임·14구간·72정책·34쌍·정규화2551/수식47에 실험을 중복 합산하지 않는다.
- 다음 우선: 독립 30FPS/브라우저 참조를 확보해 M3 첫 증거를 만들고, **CE Quantum, DD Stage3, AD Galaxy/Infinity**의 정상 진입 경로, **IMR 다음 Rank/스케일링**, **TPT 실제 tick 및 UI**를 확대한다.


## 2026-12-11 PR #51 원본 검증·첫 Prestige 회복

- [실제 실행 결과 및 재개 명령](reports/shark-prestige-native-recovery-20261211.md). 기존 CI 실패를 재현하고 s1→s3 캐시 지연, 긴 dt의 Decimal 구매 경계 불일치를 수정했다. 모든 calc(0.1)을 유지하고 고정 캐시만 생략한다.
- 원본 첫 Prestige: 상한600 **3052.4초**, 상한400 **3839.3초**, 상한300 후 재투자 **5122.2초**; 상한300은 7200초 미도달. 기존 산술 예측의 3052.2/3839/5121.9는 캐시 수정 전 이력이다.
- 실제 리셋 보상1, Fish/레벨/s1~s4 초기화, p1 비용1·생산효과3. 다음 Prestige는 첫 Shard 저축 **3052.4초**, p1 투자 **1238.3초**. 회복 기준별 시간은 보고서/JSON에 분리했다.
- 원본 관측은 `prestige-native-sparse-samples.json`, 회복은 `prestige-recovery-samples.json`, 축소 모델은 별도 유지. Python84 통과. 전용 CI는 네 정책을 매 틱 전체 원본 참조와 대조하며 전체 CI 성공 후 병합한다.
- M2/E3 범위. 원본 기존14구간/72정책/34쌍·정규화2551·수식47·M3=0·자동밸런스 적격0 유지; 신규 별도 실험을 합산하지 않았다.
- 다음: 정상30FPS/같은 행동예산 참조 및 TPT P→p11→둘째 P 독립 원본 확인. 반복 Prestige의 목표보상/시간주기 최적화와 Core는 미완료.


## 2026-12-11 Shark 제한 산술 모델 추가 (원본 장기 실행과 별도)
- [결과](reports/shark-prestige-projection-20261211.md): 기존 원본 92 체크포인트 재생 대조, 29정책×3시계=87개 모델 예측. 10Hz/30Hz 생산 및 행동 빈도를 분리했다.
- 모델은 기존 부분 원본 자료에 근거하나 320초 이후 원본 관측 미인증, M2 이하·자동 밸런스 false. 통합 원본 성장 구간/정책 통계에 추가 합산하지 않는다.


## 2026-12-11 Shark s2 첫 실제 구매 연속 성장 모델

- 고정 공식 원본 VM에서 10Hz 정책 320초·3종 × 33개 상태를 실행. [기준 240초](reports/shark-first-s2-investment-240s-20261211.md)와 동일 첫 240초 검증. [원본 결과](reports/shark-first-s2-reserve-320s-20261211.md).
- s1 구매 120초 중단: Lv.7 **170.2초**→s2 **188.2초**. s1 구매 240초 중단: Lv.7 **270.7초**→s2 **284.2초**. 계속 s1 구매 시 320초 내 미도달; 결측값 보존.
- 신규 14번째 M2 성장 구간을 레지스트리에 통합. 전체 **14구간·72정책/52 관측·20 미도달**, **34 정책 비교/22 양쪽 관측·12 결측**. 목표시간 정책 선택 CLI도 실제 첫 s2 기한 선택 지원.
- 원본 10Hz vs 30FPS 모형의 동일 120초 Fish 잔액 차이 54.8385%; 이를 독립 브라우저 오차나 인게임 평균 시간으로 혼용하지 않음. M3/자동 밸런스 증거 없음.


## 2026-12-11 목표 도달 정책 선택기 추가

- [원본 관측 데이터 제한 1차 목표시간 정책 선택기](growth-models/goal_policy_selector.py)를 기존 13구간/69정책 증거·3개 동일 출발 상태 2목표 코호트에 연결. CE·DD·Shark 허용 이벤트/관측값만 선택한다.
- CE 첫 CPU/Base 목표 선호 역전, DD Fire1 주입 상태 분리, Shark Lv.5 93.4667초/Prestige 120초 미도달을 테스트. 목표 미달을 불가능 판정하거나 초과 구간으로 외삽하지 않는다.
- 기존 새 게임용 `python -m balance fit`과는 분리되어 원본 외부 게임의 파라미터 역산·정상 플레이 시간 예측/자동 밸런스 인증을 하지 않는다. 신뢰등급 E/M 변경·신규 원본 실행·M3 승격 없음.


## 2026-12-11 Shark 120초 원본 연속 투자 및 Prestige 조건

- 고정 원본 Shark VM의 신선한 시작 상태부터 `updateTemp/calc` 및 Shark 레벨/s1 실제 구매를 30Hz 120초 연속 실행. [4정책 결과](reports/shark-prestige-continuation-120s-20261211.md), [스냅샷](games/shark/prestige-continuation-120s-samples.json), 42초 이전 결과 교차검사.
- 레벨만/최초 s1 1회는 Lv.5 미도달. s1 반복 2정책은 Lv.5 **93.4667초**, 종료 Fish/s **9,920**, s1 구매 61회. 최초 Prestige 해금·리셋은 4정책 모두 `null`·0회.
- 신규 성장 구간 1개/정책4개 추가로 전체 **13구간·69정책(목표 도달 50·미도달 19)**, 정책 비교 **31쌍(양쪽 도달21·결측10)**. 정규화 2,551개·대표 수식 47개 변화 없음. 원본 부분 전이 E2/M2, E4/M3 아님.
- 240초·5정책 초안은 210초 원본 VM 호출 제한으로 실패하여 미검증 결과로 기록, 이후 120초로 축소하고 회귀 고정. 실제 게임의 유저 진행시간을 의미하지 않는다.


## 2026-12-11 다중 목표 정책 비교 추가

- [다중 목표 Pareto 경계](reports/multi-goal-policy-frontiers-20261211.md): 기존 CE 5정책·DD 14정책을 동일 시작 상태 3집단으로 나누어 2개 목표의 조기 도달 시간을 비교했다. 19개 중 9개가 두 목표 모두 관측, 10개는 결측. 관측 비지배 7개(동률 포함), 지배 2개.
- CE 첫 CPU/첫 Base 구매 순서의 상충관계와 DD Fire1 상태별 Gold 2천만/10억 정책 역전을 별도 기록. 미도달 정책은 열등 판정하지 않으며 Fire1가 다른 시작 상태를 교차 비교하지 않는다.
- 기존 자료의 2차 계산으로 신규 원본 런타임 실행·독립 원본 검증은 **없다**. M2/자동 밸런스 불가 유지. `python growth-models/multi_goal_frontiers.py --check` 및 회귀 테스트 추가.


## 운영 방식 전환 공지 (2026-12-11, 현재 적용)

**성장 모델 중심 운영 방식으로 전환했다.** [상세 가이드](docs/growth-model-first-mining.md), [성장 구간 템플릿](growth-models/SEGMENT-TEMPLATE.md), [지표 계약](comparisons/metric-contracts.md)을 적용한다. 작업 비중 30/40/20/10%는 설계 **목표치**, 실제 투입 시간의 측정이 아니다.

- 이전 정규화 2,551개, 대표 수식 47개 및 고정 출처·회귀 테스트는 **그대로 유지**한다. 새 방식 문서 반영만으로 신규 콘텐츠의 원본 검증이나 성장 모델의 정확성이 증가한 것은 아니다.
- DD Gold/Fire/Dragon 30분 및 Stage2 저축 4시간 모델은 소스 일부와 실험적 구매 정책을 연결한 **제한적 M2 후보**로 분류한다. 정상 플레이·전체 해금·시뮬레이터/원본 화면 체크포인트 대조 없이는 M3가 아니다.
- TPT `doReset` 전체 28개 메서드의 2,606개 테스트는 **일부 상태의 개별 함수 실행**이며 전체 프레스티지 루프·저장·사용자 도달시간을 뜻하지 않는다. 부분 증거 E2와 부분 통합 예외를 구분한다.
- E/M 단계 또는 자동 밸런스 가능한 레코드의 **실제 최신 수량은 데이터 감사로 확인 후** 기록한다. 전수 완료율은 여전히 미확정이며 기존 `tools/design_readiness_audit.py` 자동 입력 조건은 그대로 유지한다.
- 진행 결과 표는 향후 후보/레코드/공식 수와 별도로 **검증된 성장 구간, 실제 목표 도달, 기준선 대비 정책 비교, 원본 참조 오차, 미해결 핵심 루프**를 보고한다.

---


표의 후보는 정적 선언, 등록 객체, UI와 수식 항목을 자료별로 식별한 수다. 정규화는 JSON Schema를 통과한 레코드 수다. VERIFIED 상태는 기록된 사실이나 시험 지점에 대한 상태이며 모든 분기와 효과를 포함하는 콘텐츠의 전수 완료 수로 사용할 수 없다.

| 게임 | 식별 후보 | 정규화 | 수식 | 이번 실행의 대표 검증 | 성장 모델 |
|---|---:|---:|---:|---|---|
| Calculator Evolution | 187 | 187 | 11 | 12개 테스트. 구매, 연구, 프레스티지, 경계·상한·유지 | 180초·3정책, 생산/비용 4조합 |
| Prestige Tree Rewritten | 531 | 543 | 8 | 원본 11건, 인벤토리·시뮬레이터 검증 | 초기 계층 리셋의 즉시/지연 |
| DodecaDragons | 820 | 710 | 5 | 원본 8건, 인벤토리·시뮬레이터 검증 | 초기 Gold·Miner, 비용 및 성장 값 변동 |
| Shark Incremental | 691 | 128 | 7 | 원본 Decimal 32건 | 24초·3정책 |
| Incremental Mass Rewritten | 1469 | 962 | 7 | 원본 Decimal 27건 | 60초·2정책 |
| Antimatter Dimensions | 766 | 21 | 9 | 격리 수치 대조 246건, 정책 회귀 3건 | 초기 2티어·3정책, 비용/생산 9조합 |
| 합계 | 4464 | 2551 | 47 | 테스트 단위가 게임마다 달라 합산하지 않음 | 모든 모델은 범위 지정 부분 재현 |

여섯 게임에서 전체 콘텐츠 수, 전수 추출 완료 수, 전수 실행 검증 완료 수, 전체 미분석·접근 불가 콘텐츠 수와 완료율은 미확정이다. 후보별 세부 상태와 아직 대상이 없는 관계는 `python database/query.py audit`로 갱신한다. 이번 색인에서 정규화 관계의 누락 대상은 0개였다.

## 작업 단위 기록

- **CE** · `games/ce/`에서 인벤토리와 정규화 데이터를 생성했다. 표시/계산 차이와 엔진에 민감한 경계를 테스트했다. 전체 연구·그리드·저장 복구·후반 시뮬레이션은 남아 있다.
- **TPT/DD** · 두 게임의 `source-audit.cjs`와 테스트를 추가했다. 오프라인 단위와 Miner bulk 차이는 별도 실행으로 확인했다. 나머지 엔티티 효과·유지 조건을 재감사해야 한다.
- **Shark/IMR** · `games/shark-imr.cjs`에서 배포 스크립트를 격리하여 런타임 레지스트리와 초기 궤적을 얻었다. UI와의 대조, 조건부 등록과 중복 처리, 후기 경로가 남아 있다.
- **AD** · 웹 배포가 명시한 원본 커밋과 AST 인벤토리를 사용했다. 일부 정적 비용·리셋 보상·제한·틱의 동작을 검증했다. 저장 이전·동적 구조·다단 계층 후반은 남아 있다.
- **통합 도구와 설계** · SQLite 검색·관계, 신규 밸런스 CLI, 민감도·역산, 초기 비교와 가이드를 작성했다. [열린 문제](ISSUES.md)와 [재개 순서](HANDOVER.md)를 유지한다.

Prestige Tree Classic 1.2는 보조 버전이다. 공식 배포 파일 17개 중 16개가 고정 원본과 일치했다. 보조 버전의 후보와 정규화 레코드는 각각 24개이며 수식 2개가 포함된다. 표의 6종 주요 분석 수에는 합산하지 않았다. [Classic 분석과 재현](games/tpt/classic-1.2/README.md)

## 2026-12-10 ChatGPT 추가 마이닝 (DD 정적 상수)

- DodecaDragons 웹 1.0.0 계열의 고정 배포 인벤토리에서 정적 비용 상수 153개와 업적 요구 상수 300개를 정규화했다. `cost-records.json`, `achievement-records.json` 및 재생성 도구를 추가했다.
- DD 정규화 13 → **466개**, 6개 게임 합계 247 → **700개**. 기존 47개 수학 공식 수는 그대로다.
- 신규 453개 레코드는 원본 정적 상수의 값과 출처만 검증 대상으로 삼는다. **실제 효과, 동적 가격 공식, 업적 판정, 초기화 및 후기 성장 검증은 완료하지 않았다.**
- 6개 게임의 인벤토리와 정규화 ID 대응을 감사했다. 같은 ID만으로는 콘텐츠 전수 검증 여부를 판정할 수 없으며 전수 완료율은 여전히 미확정이다.
- 신규 Python 테스트·CI는 [PR #2](https://github.com/ball7847/incrementalheesoo/pull/2)에 포함했다. 연구 비용 원본 실행 검증은 별도 [PR #1](https://github.com/ball7847/incrementalheesoo/pull/1)에서 진행한다.

## 2026-12-10 추가 마이닝: 정적 선언·런타임 비용 및 AI 사용 적합성

- **TPT Rewritten**: `games/tpt/declaration-records.json`에 정적 등록 선언 531개를 추가했다. 계층·업그레이드 등의 `static_fields`와 동적 콜백 **이름만** 기록하고 실제 효과/비용 계산은 미검증. 12 → **543**.
- **DodecaDragons**: 초기 상태 235개와 지옥 계층 명칭 9개를 정규화했다. 이전 비용 상수 153·업적 요구 상수 300을 포함해 466 → **710**.
- **IMR**: 고정 런타임 레지스트리의 Decimal 비용 속성 **955개**를 정규화했다. 표준 표기 445개, `ee...` 초대형 142개, `(e^Infinity)Infinity` 비유한 368개. 모두 실제 구매 가격과 적용 조건 검증 전에는 시뮬레이터에 자동 투입 금지. 7 → **962**.
- 총합 **2,430개**, 신규 **1,730개**(기존 700 + TPT 531 + DD 244 + IMR 955). 전체 47개 수식은 기존 값 유지. 6개 게임 콘텐츠 모집단과 전수 검증률은 여전히 **미확정**이다.
- 재생성·테스트·감사: `tools/normalize_source_candidates.py`, `games/imr/normalize_costs.py`, `tools/design_readiness_audit.py`.
- [정적 선언 배치](reports/static-declaration-batch-20261210.md) · [IMR 값의 분류](reports/imr-runtime-costs-20261210.md) · [AI 밸런싱 준비 감사](reports/design-readiness-20261210.md).


## 2026-12-10 원본 런타임 CI 강화 (PR #9)

- [원본 실행·정밀도 감사](reports/runtime-regression-20261210.md)에 6종 게임의 고정 배포 버전/원본 커밋 회귀 테스트 범위를 명시했다.
- 기존 CE·Python CI 외에 TPT, DD, Shark, IMR, AD를 포함하는 GitHub Actions를 추가했다. 신규 테스트는 PR에서 모두 성공했다.
- DD: Gold 0~500의 정수 501개 × Platinum 설정 3개 = 1,503개 원본 광부 구매 상태를 재현했다. 개별 구매와 일괄 구매량이 다른 상태는 35·53·57개였다.
- IMR: 원본 런타임에서 955개 고정 비용 스냅샷을 대조하고, 함수형 비용 58개는 검증 전 단계로 구분했다. `ELEMENTS.upgs` 79·81·108·255는 같은 고정 원본을 다시 실행해도 초대형 가수의 차이를 관측했다. 원인 불확실·직접 시뮬레이션 투입 금지.
- Shark/IMR의 느린 전체 초기 궤적은 CI에서 기본 제외하며 대표 공식·등록객체·가격 스냅샷을 대조한다. 기존 궤적 산출물은 보존했다.
- 정규화 데이터 2,430개와 공식 47개의 합계는 이번 작업에서 변경하지 않았다. **게임 전체 전수 완료율은 여전히 미확정**이다.


## 2026-12-10 Shark 비용 함수 실행 표본

- 원본 SHA로 고정된 Shark `SHARK_UPGRADES` 비용 함수 **23개**를 호출해 레벨 E(0), E(1), E(2)의 **69개** 런타임 출력값을 확보했다. 호출 오류 0개.
- 출처와 초기 상태가 명시된 `games/shark/cost-records.json` 23개를 추가했다. Shark 정규화 **7 → 30**, 6개 게임 합계 **2,430 → 2,453**.
- `numeric_simulation_ready: false`로 실제 구매·할인·해금·스케일링까지 검증되지 않았음을 명시했다. [분석 보고서](reports/shark-cost-probe-20261210.md).
- 전체 수학 공식 레코드 47개는 변경하지 않았으며 전수 완료율은 미확정이다.


## 2026-12-10 Shark 후속 94개 비용 함수 검증

- AUTOMATION 23, REMNANT_UPGS 20, SPACEBASE_UPGS 22, UNDEAD.upgrades 8, DECAY_CHAIN 17, RUNE_UPGS 4 = 신규 비용 함수 94개의 레벨 0·1·2에서 **282개 출력을 고정 원본 런타임에서 확인**했다(호출 오류 0개).
- 기존 Shark 23개 비용 함수·69개 표본과 합쳐 **117개 함수·351개 표본**이다. 정규화 Shark 30 → **124**, 전체 합계 2,453 → **2,547**. 기존 47개 수식은 변화 없다.
- [확장 감사](reports/shark-extended-cost-probe-20261210.md)에 원본 고정과 실행 정책, 실제 구매·할인·해금 미검증 범위를 기록했다.


## 2026-12-10 Shark 원본 구매 상태 8개

- `s1` 업그레이드의 개별 구매/최대 구매·해금·통화 차감을 원본 런타임 8개 조건에서 직접 대조했다. Shark 레벨 3, Fish 1,000에서는 개별 구매 후 s1 레벨 1/Fish 900, 최대 구매 후 s1 레벨 25/Fish 약 15.02673이다.
- 최대 구매가 중간 레벨 누적 합계가 아니라 최종 레벨 가격만 차감하는 원본 경로를 확인했다. [상세 실험](reports/shark-purchase-paths-20261210.md).
- 원본 실행이 검증된 범위의 상호작용 레코드 2개를 추가해 Shark **124 → 126**, 전체 **2,547 → 2,549**다. 모든 업그레이드/프레스티지와 장기 성장 전체 검증을 의미하지 않는다.


## 2026-12-10 Shark s2 / p1 구매 검사

- s2 Fish 구매: Shark Lv.7 필요, 시작 비용 1e6 Fish인 조건에서 4개 상태 실행 검증. p1 Prestige Shards 구매: 최초 Prestige를 1회 수행한 상태가 필요하고 시작 비용 1 Shard인 조건에서 4개 상태 검증.
- 실제 원본 구매·잔액·해금 결과 8개를 고정해 구매 상호작용 2개를 추가했다. [결과](reports/shark-multi-currency-purchase-20261210.md).
- Shark 정규화 **128개**, 6개 게임 합계 **2,551개**, 기존 수학 공식 47개 유지. 프레스티지 리셋의 정확한 보존 범위는 미완료.

## Shark 리셋·구매 정책 정적 감사

- 고정 원본 resets.js, shark.js, currency.js 등에서 리셋 8종의 진입·지급·초기화 연쇄와 구매 공식 7종, 무차감 조건을 정적 대조했다. [보고서](reports/shark-reset-matrix-20261210.md).
- 6개 독립 원본 실행 회귀 사례를 작성했다. 이번 기록은 실행 성공을 선언하지 않는다. 정규화 레코드 2,551개 및 대표 수식 47개 유지.

## 2026-12-10 Shark 조건부 리셋·자동화 검증

- 고정 배포 원본의 Core 6, Humanoid 9, 태양계 2, Black Hole 4, 게이트 5개 총 **26개** 격리 조건별 원본 회귀 시나리오 추가.
- Shark/Upgrade/Prestige 자동화의 unlock·toggle·bulk 지출에 **10개** 독립 검사 추가.
- Humanoid 목표 3의 탐험 깊이 복구가 연쇄 Core 리셋에서 일부 취소되는 순서 의존성 발견 및 회귀 고정. [검증 보고서](reports/shark-conditional-reset-automation-20261210.md).
- 6종 정규화 **2,551개**, 대표 수식 **47개** 그대로. 테스트 통과 범위를 전체 플레이의 전수 검증으로 표현하지 않는다.

- Shark AUTOMATION 등록 23종의 최초 비용·통화·레벨 상한·최소 간격 원본 표본을 고정하고 CI 대조를 추가했다. [자료](games/shark/automation-interval-samples.json). 해금 후 자동 동작의 성공 검증과 별개다.

## Shark Prestige·Core 보상 함수 58개 격리 원본 실행

- 누적 Fish 16개 경계 × 기본/연구 p4/Shark Lv.20 3종의 Prestige 보상 **48개**, 누적 Prestige 10개 경계의 Core 보상 **10개**, 총 **58개 원본 실행 표본**을 추가했다. [보고서](reports/shark-prestige-core-gain-20261210.md).
- 보상 경계와 두 계층의 누적량 기반 해금 조건을 검사하며 정상 플레이 경로·후기 진행·시간 역산으로 해석하지 않는다. 전체 정규화 2,551개/대표 수식 47개 유지.

## DD 원본 Miner 개별·일괄 구매 확장 (2026-12-10)

- 기존 Gold 0~500 × Platinum 3가지의 1,503상태 외에 Gold 501~2000 × 3가지의 4,500상태를 추가했다. 총 **6,003상태**, 구매 수 불일치 **503상태**(503/6003≈8.38%).
- 신규 4,500상태의 불일치 358건 모두 일괄 구매가 개별 반복보다 광부 1개 적었다. 범위·한계는 [실험](reports/dd-miner-bulk-expanded-20261210.md).
- 추가 수치 관측이며 전체 레코드 2,551개·대표 수식 47개는 변경 없음.

## DD 구매 정책 300초 시간축 원본 함수 관측

- 0.5초 고정 생산·매초 클릭·틱당 원본 구매 함수 호출의 **9개 정책 × 300초** 격리 궤적, **10초 간격 270개 체크포인트** 기록. 0/1/2 Platinum index3에서 single과 bulk의 300초 Miner 개수는 각각 36/38/40으로 같았지만 5·10 Miner 도달 시간 및 Gold 잔액은 달랐다. [보고서](reports/dd-native-time-policy-20261210.md).
- 이 스케줄은 명시적으로 구성한 모형이므로 완전한 인게임 타이머/해금 경로가 아니다. 정규화 레코드 2,551 및 공식 47은 변경하지 않는다.

## DD 원본 150ms 생산 갱신 / 500ms 적립 검증

- 배포 코드의 `updateSmall` 150ms·`updateLarge` 500ms, 생산 기준식과 실제 Gold 적립 코드를 고정 SHA에서 대조하고, 50ms 공통 정수 시계로 300초 × 9정책에 적용했다. 이전 즉시 500ms 생산 모형과 이번 9개 시나리오의 최종 Miner·Gold·마일스톤 시간이 일치했다. [보고서](reports/dd-update-cadence-equivalence-20261210.md).
- 브라우저 타이머 지연·Fire/Dragon·자동화·오프라인 및 정상 해금 경로는 여전히 제외한다.

## TPT Rewritten 콜백·조건 호출 원본 AST 지도

- 배포 파일 SHA-256 검증으로 31개 레이어 선언 안의 **2,116개 콜백 함수 표현식**(layer 518, upgrades 602, milestones 125, buyables 486, challenges 46, bars 4, clickables 235, achievements 100)을 식별했다. 관련 헬퍼 호출의 콜백별 정적 참조 1,165개도 위치와 함께 고정. [보고서](reports/tpt-callback-dependency-audit-20261210.md).
- 함수 본문의 호출 위치 식별과 실제 UI 노출/해금/효과 실행은 분리한다. 기존 531개 콘텐츠 후보 및 정규화 TPT 543개, 전체 2,551개·수식 47개는 변경하지 않았다.

## TPT 동적 콜백 첫 원본 실행 (2026-12-10)

- 기존 2,116개 정적 콜백 지도에서 `layerShown()` 15종을 선택해 7개의 독립 해금·마일스톤·업그레이드 상태에 실행하여 총 **105개 Boolean 관측값**을 확보했다. [분석 보고서](reports/tpt-layer-shown-runtime-20261210.md).
- UI 표시 판정이 정상 진행 경로 또는 구매 가능 상태의 전수 검증이 아님을 명시. 기존 2,551개 정규화 레코드와 47개 수식 유지.

## TPT 31계층 전체 표시 함수 런타임 검증

- 고정 원본 `layerShown` 31개를 해금/마일스톤/업적/강화 주입 상태 17종에 직접 실행해 **527개** Boolean 결과를 관측하고 고정했다. [보고서](reports/tpt-all-layer-visibility-20261210.md).
- p와 a의 초기 노출, sc의 a21+scShown AND, ab의 t/s OR을 구분. 중복된 기존 15계층 실험과 대조했다. 도달·재화 획득은 미검증이며 전체 정규화 2,551 및 대표 수식 47 유지.

## TPT 다섯 계층 doReset 직접 호출 행렬

- 고정 원본 `p,t,e,s,m` 콜백 **5개×리셋 계층13개×조건16개=1,040회** 실행. `layerDataReset` 호출 **560개**, 보존 목록 비어 있지 않은 호출 **187개**. `s`의 q2 보존 buyables/spent는 q/h 리셋 주체에서만 생기는 분기를 검증했다. [보고서](reports/tpt-reset-retention-matrix-20261210.md).
- 전체 계층 리셋과 저장 상태까지 실행한 것은 아니다. 전체 정규화 2,551개·대표 공식47개 유지.

## TPT Space 실제 layerDataReset 저장 필드 검증

- 원본 `s.doReset`, `layerDataReset`, `resetBuyables`, `layOver`를 결합한 **8개 독립 저장 상태**를 실행했다. q2 마일스톤과 q/h 리셋에 따라 `spent` 및 `buyables`이 보존되지만 `spentOnBuyables`은 다시 0이 되는 점을 확인했다. [결과](reports/tpt-space-integrated-reset-20261210.md).
- 실제 mod.js의 항상 보존 목록 및 utils.js의 초기화 함수까지 통합했고 auto/autoBld/pseudoUpgs 유지도 검증했다. 레이어 등록의 전체 구매 목록, 전체 rowReset/저장은 미검증. 정규화 2,551·대표 수식 47 유지.

## DD Fire 강화 6종 원본 개별·일괄 구매 비교

- 고정 배포 break_eternity/constants/fire 원본의 구매 명령으로 **6강화 × 16잔액=96개** 격리 상태를 실행. 구매 레벨 차이는 **1개**(Fire 강화4, Fire=500, single Lv1/bulk Lv0). 잔여 Fire 문자열 불일치 34개, 절대차 1e-7 초과 29개 관측. [보고서](reports/dd-fire-native-purchase-20261210.md).
- Fire/Dragon 정상 진행 및 해금 비용·시간은 이번 결과 범위 밖. 전체 정규화 2,551개, 대표 공식 47개 보존.

## DD Dragon 업그레이드 및 해금 임계 37개 원본 호출

- `upgradeDragon(1..10)` 비용 아래/정확/위 30상태, `unlockDragon`·`buyFireUpgrades` 6상태, UI 미경유 직접 호출 1상태, 총 **37개** 실제 배포 함수 실행. Dragon 단계 업그레이드 **1~4 소비, 5~10 보유 문턱만 검사**하는 경계 확인. [보고서](reports/dd-dragon-threshold-audit-20261210.md).
- DOM과 addUnlock 업적 전파는 모사하므로 정상 해금 경로 미검증. 전체 정규화 2,551건·수식 47개 유지.

## DD 초기 Gold·Fire·Dragon 연계 생산·구매 (2026-12-11)

- 원본 구매·해금 함수와 고정 초기 생산 식을 결합한 **8정책 × 1800초**, 30초 간격 **480개 체크포인트** 실행. Dragon 해금 single164초/bulk173초, Fire 탭 single501초/bulk508초, Miner50개 single350.5초/bulk357초. Fire 강화1을 8회 구매하면 종료 Fire/s는 약11.175, 미구매면 1. [보고서](reports/dd-gold-fire-dragon-1800s-20261211.md).
- 8정책 모두 Gold250만 미도달로 성체 Dragon의 원본 동작이 발동하지 않은 상태다. 제한적 초기 모델이며 실제 전체 브라우저/실사용 최적 정책 주장은 금지.

## DD Fire 탭 이후 광부 구매 중단·성체 Dragon 도달 (2026-12-11)

- 초기 native Gold–Fire–Dragon 경제에 **구매 중단 저축 정책 4개×14400초**, **2분 간격 480개 관측점**을 추가했다. Stage2(성체) 진입: single 기본7652초/Fire1 구매7112초, bulk 기본7659.5초/Fire1 구매7119.5초. Fire1 구매로 **540초** 빠른 성체 진입을 관측했다. [보고서](reports/dd-adult-dragon-savings-14400s-20261211.md).
- 원본 Stage2 ×100 Fire 생산 효과는 실행에 포함하지만 브라우저/모든 중후반 생산·해금은 미포함. 6게임 정규화2,551·대표 수식47 유지.

## TPT 리셋 28개 정적 지도 + 10개 실행 확장 (2026-12-11)

- 원본 `doReset` **28개**의 AST에서 `layerDataReset` 포함 28, `keep.push` 포함 18, `player.*` 직접 쓰기 포함13개, 고유 쓰기 경로의 콜백별 합32개 및 조건문78개를 식별했다. [AST 지도](reports/tpt-all-reset-effect-map-20261211.md).
- 그중 기존 실행 5개 외 10개를 **630개 주입 상태**에 추가 실행하여 `layerDataReset` 238회·보존 목록51회·`addPoints('id',4)` 4회 관측. 기존 1,040회와 합쳐 15개 콜백의 1,670개 독립 실행 표본. [실행 보고서](reports/tpt-other-reset-callbacks-20261211.md). 이때까지 나머지 13개 콜백은 미실행이었으나 아래의 신규 실행 936건에서 추가 대조했고, 전체 rowReset 검증은 미완료.
- 기존 6게임 정규화 2,551개·대표 수식 47개·전체 콘텐츠 전수 완료율 미확정 유지.

## TPT 나머지 13개 리셋 메서드 원본 실행 완료 (2026-12-11)

- g/h/q/o/ba/ps/n/hs/i/ge/en/r/ai **13개 × 리셋 주체 12개 × 조건6개 = 936회** 원본 doReset 메서드 직접 실행. `layerDataReset` 스파이 호출 **378건**, **스파이 호출이 없는데도 관측 player 필드가 바뀐 사례 246건**. [원본 전후 비교 보고서](reports/tpt-remaining-reset-runtime-20261211.md).
- 누적 기존5개1,040회 + 추가10개630회 + 나머지13개936회 = **28개 모든 소스 선언 doReset 메서드에 대한 2,606회 격리 콜백 실행**. 실제 게임 rowReset/저장·전체 진행 시뮬레이션은 미완료. 기존 2,551개 정규화·47개 대표 수식 및 밸런싱 준비 플래그는 변경 없음.

## 성장 모델 중심 전환 후 실제 적용 (2026-12-11)

- 기존 DD 두 구간 및 CE/TPT/Shark/IMR/AD 각 한 구간을 **원본 증거 출처·시작 상태 주입 여부·정책·목표 이벤트·시간·미포함 규칙**에 따라 분리했다. **6게임·12구간·65정책**. 목표 도달 시각 기록48, 목표 미관측17. [레지스트리](growth-models/segment-registry.json).
- [동일 구간 29쌍 정책 비교](growth-models/policy-comparisons.json) 중 양쪽 시간 값이 있는20쌍만 절대·상대 시간 개선을 계산하고 나머지 9쌍은 null 처리했다. [계산 보고서](reports/growth-segment-portfolio-20261211.md).
- 모든 기존 모델을 **M2(부분 상태 전이), E1/E2(증거 한계)**로 분리 표시했다. 이는 **기존 자산의 보수적 재분류**이며 완성된 M3 구간, 원본 게임 전체 실제 플레이 측정, 사용자의 게임 자동 밸런스 입력 준비를 인증한 결과가 아니다. 원래 정규화2,551개·대표 수식47개 유지.

## TPT 초기 8계층의 원본 리셋 연쇄 통합 (2026-12-11)

- [24개 가상 주입 상태의 실제 `rowReset` + 8계층 `doReset` + 실제 `layerDataReset` 실행](reports/tpt-early-integrated-rowreset-20261211.md). 원본 rowReset 72회·계층 doReset 192회·layerDataReset 162회. 수치 엔진과 모듈 초기화·항상 보존 배열의 고정 원본을 사용했고, 각 계층 저장 필드의 전후 값을 기록했다.
- q2 + q/h 주체에서는 Space의 buyables/spent 유지, ma 주체에서는 upgrades만 유지, 일반 리셋 이후 spentOnBuyables 초기화를 기존 부분실험과 교차 확인했다. **가상 시작 상태·초기8계층 레지스트리**, 정상 해금/전체 `doReset`/저장 파일·프레스티지 회복 시간은 미검증. 당시 7구간·33정책의 M2 판정과 자동 밸런스 게이트는 변경하지 않았다. 이후 Shark 42초 구간을 추가해 현재 8구간·36정책이지만 전부 M2 이하로 유지한다.

## TPT 첫 P 전이·보상·게이트 원본 통합 (2026-12-11)

- 원본 `getResetGain`, `canReset`, `doReset`, `rowReset`, `addPoints`, `sc.js` 소프트캡 및 P 계층 기본 메서드를 통합해 **11개 Points 주입 상태** 테스트. 요구10, 보상 Points10→P1·40→P2·90→P3·1000→P10 확인. 8개 리셋 성공, 3개 미달. [원본 실행 결과](reports/tpt-first-prestige-native-boundaries-20261211.md).
- 공통 업적·마일스톤 계산, activeChallenge 완료, 전체 side row 및 temp 재계산은 대체 함수로 관측했으므로 리셋 전체 부수효과/정상 도달 시간은 아님. 이 작업으로 기존 TPT M2 구간을 자동 M3로 승격하지 않음.

## Shark 42초 원본 성장 정책: 단발/반복 s1 비용과 잔고 역전 (2026-12-11)

- 고정 원본 `updateTemp`, `calc`, `upgradeShark`, `buySharkUpgrade`를 **42초×3가지 30FPS 정책**에 연결하고 매초 잔고·생산·레벨 및 실제 구매 이벤트를 기록했다. [보고서](reports/shark-s1-investment-42s-20261211.md).
- s1 최초 구매 **21.7333초**, 단발 구매시 기준선 Fish 잔고 첫 역전 **25.9333초**, 즉 구입 후 **4.2초**. 42초 기준 단발 Fish 약972.87/생산48·기준선 Fish586.47/생산24, 반복 s1 18회 Fish 약19.35/생산456. 투자 후 잔액 역전과 투자 전체 경제 ROI는 별개이고, 반복 구입은 42초 내 역전 없음. 게임 전체·실제 인간 클릭·후기 성장은 미검증.

## TPT source-native 첫 P→p11→두 번째 P 연속 성장 (2026-12-11)

- 배포 `modInfo.initialStartPoints=10`, P 최소 요구10·P1, 원본 `h.costMult11/costExp11`·`p11.cost`=1P, 원본 `buyUpg/canAffordUpgrade`, `getPointGen`(구매후 1 Points/s), `getResetGain/canReset/doReset`를 연결한 25초 5정책. 즉시 구매 둘째 P10초·2초 지연 12초·5초 지연 15초·미구매 미도달. [상세 보고서](reports/tpt-p11-two-prestige-cycle-20261211.md).
- 업적/마일스톤/도전·다른 계층 미해금, 원본 temp전체 재산출과 브라우저 tick은 제외. 0.5초 인위적 스케줄러 정책 실험이므로 일반 플레이 기록·M3 인증 아님. 기존 데이터 준비도 플래그 변경 없음.

## IMR 원본 첫 Rank·Muscler 투자 90초 성장 경로 (2026-12-11)

- 원본 getPlayerData+temp, `updateTemp/calc/updateRanksTemp/RANKS.reset/BUILDINGS.buy`로 **90초·20FPS·5정책** 비교. Rank5.05초, Muscler 첫15.05초, 3회째30.10초. Rank-only 대비 Mass 잔액 역전 1회 투자25.10초, 3회 투자38.45초. Rank 10초 지연 시 Lv.3 35.05초. [분석](reports/imr-rank-muscler-90s-20261211.md).
- Rank만 실시 시 Mass/s1, Muscler Lv3은 Mass/s4; 방치 Mass/s2이나 Rank 보상의 신규 해금 가치를 환산 불가. 90초 이후·전체 스케일링 및 저장/오프라인·브라우저 입력은 미검증. M2 유지.

## DD 성체 Dragon Stage2 이후 14개 Fire2/4/5 성장 정책 (2026-12-11)

- [고정 배포 Gold/Fire 분기·Fire 구매 원본 함수 실행](reports/dd-post-adult-fire-investment-14400s-20261211.md). **4시간 주입 상태2종 × 강화 조합7종 = 14정책, 4시간 후속·1,680 체크포인트**. Gold2천만 10정책 관측/4정책 미도달, 14정책 Stage3 Gold1조 전부 미도달.
- Gold2천만 목표에서 Fire1 미구매 Fire2+4 (116초) vs2+4+5 (147초)는 추가 Fire5 투자에 **31초 불리**하지만 Gold10억 목표에서는 5671초 vs2766.5초로 **2904.5초 유리**한 정책 역전 확인. 원본 Alchemy·Platinum과 완전한 UI/생산 스케줄이 없으므로 M2 유지, E4/M3·자동 밸런스 승격 없음.
- 공통 레지스트리 최신 6게임·11구간·60정책(목표시각46, 미관측14), 동일 구간 비교25쌍(양쪽관측19, 미달6), 정규화2,551개·대표 공식47개 변경 없음.

## CE CPU/Base 최초 구매 순서와 제한 저축 (2026-12-11)

- [33ms 원본 틱·구매 함수 240초 5정책](reports/ce-cpu-base-purchase-order-240s-20261211.md), CPU 우선 양쪽 구매 136.983초, Base 우선 저축 144.111초로 **7.128초** 지연. Base 단독 첫 획득은 저축 정책이 2.409초 앞섰다. CPU만/Base만/미구매는 복합 목표 미도달. 239.976초 후 양쪽 구매 정책의 Money/s0.0042 동일, 잔액 차0.0300069.
- SHA 원본 런타임·기계적 상점 구매는 실행했지만 프로그램 전환과 실제 클릭 정책은 제한된 외부 모델, Reboot/Quantum/브라우저 저장 미검증. **6게임·12구간·65정책, 목표 기록48개·미관측17개, 동일 구간 비교29쌍(양쪽20·미달9)**. 정규화 2,551개·대표 수식47개·M2/자동 밸런싱 게이트 유지.

## 2026-12-11 Shark 최초 Prestige 의존성 원본 상태 22개

- [s1/s2/s3 첫 비용·레벨 해금 18상태 + Prestige 보상 4상태](reports/shark-first-prestige-dependency-20261211.md) 원본 VM 직접 실행, SHA-256 고정 소스 확인.
- 첫 구매: s1 Lv.3/Fish100; s2 Lv.7/Fish1e6; s3 Lv.15/Fish1e21. 누적 Fish 1e36에서 첫 Prestige 해금 및 기본 보상 1. 성장궤적이 아닌 주입 원본 상태이므로 M0, 정상 플레이 시간/신규 M3는 확인되지 않음.
- 독립 GitHub Actions 원본 검증 스냅샷과 Python 회귀 추가. 기존 정규화 레코드 2,551·성장 구간 13·정책69에 **중복 합산 금지**.
