# 실행 목록

## 2026-12-17 최우선 PokeTree 전용 다음 작업

[PokeTree 포켓몬 성장 효과 논의/40회 측정/실행 상세](integrations/poketree/pokemon-effects-next-session.md). **효과 시스템과 효과 수치는 미승인**, 실제 PokeTree를 변경하지 않는다.

- [ ] 세 정책 `tree-first` / `leaves-first` / `balanced`가 같은 최종레벨을 만드는 이유를 **구매 이벤트 로그**로 검증. 이름만 다르고 같은 정책 경로인지 판정.
- [ ] 목표 강화 저축형 TL/LL/RL 정책, ROI형 GP 정책, 반지름형·에너지 병목형 정책의 구매 예약·자원 부재/기회비용을 구현하고 서로 다른 테스트 경로로 검증.
- [ ] TL16/20·LL20·RL20까지 관측 가능한 장기 게임시간/정밀도 조건 구축. 미도달 관측은 검열 처리.
- [ ] 포켓몬 효과(개체 수/최초/마일스톤/혼합)의 후보·상호작용을 사용자와 기획, 승인된 후보만 **게임 변경 없이 연구용 가상 시나리오**로 분석.
- [ ] 게임 코드에 실제 효과 구현은 **규칙·수치 승인 후**. 게임과 분석 엔진 양쪽 수식 검증/자동 동기화 확장.

---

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


## 2026-12-15 신규 실행 우선순위

- [ ] [#225~#229 최신 기능/원본 상태/병합 순서 및 제한](docs/latest-growth-structure-engine-handover-20261215.md) 확인 후 **HEAD 전체 CI 10/10** 성공분만 병합. 속도 강화 의존성 #225→#226→#228 먼저 처리.
- [ ] 다음: 3~5 레이어·속도 강화·반복 자동 환생·마일스톤의 통합 신규 콘텐츠 디자인 검증; 대표 fixed/hybrid prefix 정확성 및 장기 synthetic 계산을 분리.
- [ ] CE/Shark/IMR/AD/DD의 시계·bulk·reset 원본 예외와 6게임 TPT 미검토 상태를 유지하고, source-backed 범용 부분 변환 경계를 검증. 사용자 게임 미승인 규칙 자동 적용 금지.
---

## 2026-12-15 원본 Shark 자동화 시계·비선형 폴백·하드캡 최종 실물

[원본 SHA 고정 Clock/Buy 비용·범용 엔진 적용 경계·PR #202~#208 및 다음 개발 순서](docs/shark-clock-composite-handover-20261215.md)를 기존 진행 문서보다 먼저 확인한다. Shark 원본 자동화 speed-level 구매/토글/트리거는 범용 유료 purchase_action 자동화와 **서로 다른 메커니즘**이다. 전체 CI 10/10과 main 병합 결과를 매번 재확인한다.\n
---

## 최우선 재개 — 하이브리드 실행·원본 증거·UI

이전 작업의 역사적 PR 메모보다 최신 [하이브리드 엔진·원본 해금·체크포인트·UI 인수인계](docs/hybrid-structure-engine-handover-20261215.md)를 먼저 확인한다. PR #198·#199는 반드시 최신 HEAD/전체 CI를 확인하고 검증 완료분만 병합한다.

---


## 2026-12-15 추가 구현 재개 — 원본 TPT/SHARK, 고속 경계, 자동화+환생·JSON 설계

[최신 기능별 구현/증거·다음 PR 순서](docs/p1-p9-mining-engine-handover-20261215.md)를 확인한다. #181~#189에 이미 개발·테스트된 코드를 중복 개발하기보다 **원본 실증·빠른 동적 구간 폴백·복합 정책 설계**를 확장한다. 모든 항목은 최신 CI 성공/병합 확인 전에 완료로 처리하지 않는다.

---

## 최신: P1~P7 엔진 개발 2026-12-15

[실제 코드/원본 근거/검증 한계 및 다음 구현 순서](docs/whole-game-engine-development-status-20261215.md)를 우선 참조한다. #167~#179의 최신 PR/CI 재조회 후 작업한다. 아래 과거의 미완료 PR 표시는 당시 스냅샷일 수 있다.

---

## 2026-12-15 최우선 실행 대기열 — 전체 성장구조 설계 엔진 전환 (사용자 확정)

이 절은 **이전의 CE 모든 구매 시각 재현·장기 원본 게임 전체 틱 재생보다 우선**한다. [최종 목표/마이닝 규칙](docs/whole-game-growth-design-objectives.md) · [선행 관계·단계별 Done 정의](ROADMAP.md). 아래 지난 작업 기록은 보존하지만 새 작업의 우선순위로 자동 해석하지 않는다.

### 바로 다음 PR 단위

- [ ] **P1 실제 6게임 시스템/효과 마이닝**: 현재 기록/미지원 항목에서 특히 **자동화의 해금/작동/구매 정책, 레이어 게이트/진행/마일스톤, 환생 보상·연쇄 리셋·영구 보존**, 오프라인/활성 세션 규칙을 원본 소스 함수·경계/의존 관계까지 조사한 비교 매트릭스 작성. 전 구매시간·모든 틱 원본 추적 금지.
- [ ] **P2 범용 모델 스키마 확장**: Automation/Layer/Reset/Milestone/Unlock/TimePolicy 객체·영속/조건부 보존 행렬·다중 계층 상태전이 및 지원하지 않는 효과 거부. 기존 기본 경제 및 TPT/CE 제한 구간 회귀 호환성을 유지.
- [ ] **P3 빠른 구간 계산 엔진 시제품**: 구매/해금/환생/자동화의 다음 이벤트를 계산, **증명 가능한** 선형·해석 구간 점프, 동적/비선형 경계 정밀 폴백, 세부 틱과 사건·재화·시간 차등 비교 및 CPU 시간/메모리/이벤트 수 계측. 수일~수주 경제의 게임시간을 계산하며 현실 28일을 CPU 실행시간이나 최적 목표로 취급하지 않는다.
- [ ] **P4 구매·방치·오프라인 정책**: 게임 초/현실 경과/능동 조작 시간의 분리, 정책별 장기 성장시간/수동 조작 수/오프라인 생산 계약, 대표 실제 게임 사건에 한정한 교차검증.
- [ ] **P5 신규 자동화 추천**: 자동 구매·생산·환생의 해금 조건·가격·해금/구매/활성 시각·주기·정책/우선순위 후보를 만들고, 수동 조작 감소/성장시간 변화·비효율 후보를 계산.
- [ ] **P6 신규 레이어·마일스톤·환생/초기화 설계**: 레이어별 새 재화/진행·게이트/해금시간, 첫/반복 환생 시간, 보상·연쇄 리셋·보존 행렬·자동 환생/마일스톤 영구효과 및 엔딩 목표.
- [ ] **P7 전체 성장구조 수치 최적화**: 기존 수치 A·신규 업그레이드/자동화/레이어 B·혼합 C의 정책별 다목표·양방향 시간 허용 창, 민감도, Pareto, ablation/dead content, 부작용 확인. 적격 후보 없으면 null.
- [ ] **P8~P10 대표 원본 검증·통합 UI·문서**: 실제 6게임 중 필요한 몇 가지 전환점만 정밀 검증, 원본 공식/시간축 근거 유지, 장기 성능/정확도 비교 및 사용자 입력→가상 경제 JSON 출력. 원본 전체 게임 인증은 별도 엄격 기준.

### 이번 시점 확보된 출발점 (완료와 남은 목표 구분)

- [x] 기본 경제/환생/마일스톤/정책 도구와 제한 원본 TPT 구간, 신규 업그레이드 1~2개 후보의 가격·효과 대상·해금 시각 계산: [#160](https://github.com/ball7847/incrementalheesoo/pull/160) · [#162](https://github.com/ball7847/incrementalheesoo/pull/162) · [#163](https://github.com/ball7847/incrementalheesoo/pull/163). **전체 레이어/자동화 통합 추천은 미구현**.
- [x] CE 원본 33ms 고정 Money 생산 구간 5정책×19구간의 **부분 계산** 검증과 원본 187항목 미지원/근거 감사: [#164](https://github.com/ball7847/incrementalheesoo/pull/164). 원본 모든 구매시각 및 프로그램 전환은 범용 계산기에서 아직 재현하지 못함; **이를 전수 재현하는 것을 다음 필수 단계로 삼지 않는다**.
- [x] 6게임 247개 원본 마이닝 레코드/170 내부 연결 링크의 근거·연결 감사: [#165](https://github.com/ball7847/incrementalheesoo/pull/165). 이 수치는 별도의 정규화 SQLite 집계 2551개와 중복/모집단이 다르므로 합산 금지.
- [ ] 6게임 전체 경제의 완전한 공통 재현, 강한 자동 설계 근거, 전체 장기 성장 고속 시뮬레이션, 자동화/레이어/마일스톤 신규 설계는 아직 **미완료**. 기존 범위 제한 E4/M3 2구간/전체게임 0/엄격 자동밸런스 적격 0 유지.

### 대표 원본 검증을 선정하는 기준

원본 구매시각 검증은 첫 핵심 생산기, 생산배율을 바꾸는 강화, **자동화 해금/실제 실행**, 새로운 레이어 진입, 첫/대표 환생 전후, 마일스톤 효과/영구 보존, 장기 정체/성장 전환처럼 **게임 구조의 계산식이 잘못 구현되면 이후 전체 성장에 큰 영향을 주는 지점**을 선정한다. 원본의 모든 업그레이드 구매 시각을 끝까지 재현하는 일은 제외한다.

**28일 기록:** 사용자가 실제 Shark Incremental 첫 엔딩까지 **현실 28일**을 경험했고 가장 효율적으로 플레이하지 않았음. 게임을 끄거나 방치한 시간 포함. **최적 클리어 시간·게임 내 누적 활성시간·공식 보정 목표로 사용하지 않는다.**

---

## 최신 작업 우선순위 — 2026-12-15

- [x] 공식 TPT 3정책 87 체크포인트·261숫자 원본↔범용 경제 모델 대조. #136/#139 main 병합.
- [x] Shark 첫·둘째·셋째 원본 Prestige UI 3 투자시점 정책 및 SHA-256 아티팩트 확인. #137/#141/#142/#143/#144/#146 main 병합.
- [x] 사용자 게임 범용 정책 Pareto: 목표 이벤트 시간과 재화 잔액의 두 목적 분석, 오른쪽 검열 유지. #145 main 병합.
- [x] CE 원본 5정책 CPU/Base 실제 DOM 구매 및 부분 VM과 240초 수치 대조. #147 main 병합.
- [ ] [#148](https://github.com/ball7847/incrementalheesoo/pull/148) CE 원본 5파일 SHA-256·부분 VM 일치 분석 **전용 CI는 통과**, 전체 CI/병합까지 최신 head 검증 필요.
- [ ] CE CPU/Base 구매가 수익성/손익분기·장기 목표에 미치는 효과, Shark p1 Lv2·재투자 추가 원본 실험, AD 복수차원 및 다른 원본 게임 검증 범위 확대.
- [통합 설계도구·원본 인수인계](docs/growth-design-source-calibration-status-20261215.md). 엄격 E4/M3 2구간/완전 게임0/자동 밸런싱 적격0 변동 없음.


## 원본 장기 성장과 공통 수치 곡선 검증 — 2026-12-14

- [x] [#136](https://github.com/ball7847/incrementalheesoo/pull/136) TPT 공식 Vue 50ms 원본 3정책 87 체크포인트 실제 재생·잔액/생산율 1e-10 절대 오차 제한 통과 및 main 병합.
- [x] [#138](https://github.com/ball7847/incrementalheesoo/pull/138) `compare-curve` 일반화: 시작 상태·정책·단위·틱·사건 단계 강제, 재화별 오차·SHA 검사·CI 실패 판정.
- [ ] [#139](https://github.com/ball7847/incrementalheesoo/pull/139) TPT 87×3=261 숫자 원본 교차검증, 전용 소스 CI 성공·남은 최신 전체 검사 및 main 병합 여부 확인.
- [ ] [#137](https://github.com/ball7847/incrementalheesoo/pull/137) 원본 Shark 세 번째 실제 Prestige UI의 두 정책 결과/결측/보상/행동·단위 검증, 전용 CI와 전체 체크 성공 후 main 병합.
- [ ] Shark 원본 세 번째 환생 확인 후 정책별 10Hz 체크포인트·p1/Shard 재투자 여부를 비교하고, AD 복수 Dimension, CE CPU/Base 정상 구매 등 다른 원본 게임의 중간 성장 곡선을 확대. 사후에 목표 시각을 수식에 맞춰 넣는 보정은 금지.
- 변동 없는 공식 인증: 제한 E4/M3 2구간, 전체 게임 인증 0, 엄격 자동 밸런스 적격0.

## 최신 성장 설계/원본 일치 검증 — 2026-12-14

- [x] 원본 TPT 50ms UI에서 실제 Points10 이상일 때 `tmp.p.baseAmount`가 이전 틱인 현상과 버튼 잠금을 직접 재현; 고정 JSON·회귀테스트 및 신규 원본 Actions 실험.
- [ ] [#134](https://github.com/ball7847/incrementalheesoo/pull/134) `source_preproduction_cache` 기반 환생 판정 및 `action_earliest_at` 구매 보류의 최신 HEAD CI 성공·main 병합 확인.
- [ ] 실제 공식 원본 TPT의 연속 Points/생산율 체크포인트를 별도 동결하고, 신규 경제 모델의 구간별 수치 오차까지 비교한다. 도달시간만 같다는 이유로 M3 증거 등급을 올리지 말 것.
- [ ] Shark 30fps/10Hz 원본 정책의 누적 Fish·Shard·p1 구매/환생 규칙 대응 모델 구축·검증. 기존 두 번째 Prestige는 M2 증거.
- [상세 실행 가이드](docs/source-to-designer-handover-20261214.md), 현재 전체게임 인증0/자동밸런스 적격0 유지.

## 2026-12-14 신규 성장 구조 설계 도구 연결 작업

- [x] 2계층 환생 모델: [#124](https://github.com/ball7847/incrementalheesoo/pull/124) — 사용자 테스트 경제의 ore/cores/crystals/insight, 실제 재투자·리셋·보상 보존, 정책 비교 검증.
- [ ] 관측값 대 모델 시간 오차 계약: [#125](https://github.com/ball7847/incrementalheesoo/pull/125) — 데이터·테스트 등록, 최신 CI/병합 확인 필요.
- [ ] 실제 증거 파일 바이트 SHA-256 검사: [#126](https://github.com/ball7847/incrementalheesoo/pull/126) — 원본 런타임 인증과 분리, 최신 CI/병합 확인 필요.
- [ ] `cycle:<prestige-id>#N` 환생 N→N+1 주기 목표: [#127](https://github.com/ball7847/incrementalheesoo/pull/127) — 최신 CI/병합 확인 필요.
- [ ] **다음 핵심**: 위 기능을 진짜 원본 게임 1개 **동일 초기 상태·정책·시간축**의 독립 원본 이벤트 로그와 대조하고, 수치 오차/검열/상태 차이를 보고한다. 원본 게임 자체를 독립 검증하지 않고 E4/M3로 승격하거나 자동 밸런싱 승인하지 않는다.
- [인수인계·명령 및 검증 경계](docs/design-tool-current-handover-20261214.md). 신규 경제 설계기와 6게임 원본 마이닝은 통계 합산하지 않는다.

## 2026-12-14 실제 원본 게임 6종 현재 과제 (최신)

- [x] **DD 원본 상위 성장 경로**: 최초 Gold/Miner/Dragon → Fire(601s) → Alchemy(2719s 또는 Dragon2 시2250s) → 자동 Platinum 및 수동 전환·업그레이드. #108·#109·#110·#112 원본 Chromium M2, 고정 SHA 결과와 정책당 체크포인트 동결. [6게임 범위표](reports/native-six-game-research-coverage-20261214.md).
- [x] **TPT 오프라인 상한 원본 경계**: 원본 Vue P/p11 구매·save/reload, offlineProd true/false, 1800/3600/7200/3600000/3600001초 clock-only 테스트. 설정1h vs 실제 1000h 첫틱 상한 버그 확인 #111·#113. 현실 벽시계 1000h 테스트는 미완료.
- [x] **IMR Rank2→Muscler 재건**: #97·#105, 원본 Rank/Muscler HTML 버튼과 600초 Mass 잔액/생산량 검증.
- [x] **DD 동일 시점 투자정지 파레토**: #99·#101·#102·#103·#107, 3600초 Gold 잔액·Gold/s·첫 Dragon 시간을 원본 분리 목적함수로 처리. 파생 분석과 원본 신규 실행을 중복 합산하지 않음.
- [x] **Shark 첫 Prestige 후 저축7200초 원본**: [#114](https://github.com/ball7847/incrementalheesoo/pull/114), 최신 CI 11/11 후 main `ffd820b` 병합. 저축 +6387.1초 둘째 Prestige 가능 확인, p1 즉시 구매 +2105.7초. [동결 원본](games/shark/second-prestige-7200s-summary.json). 다음 과제는 셋째 Prestige.
- [x] **CE 899.91초 프로그램 두 정책**: [#115](https://github.com/ball7847/incrementalheesoo/pull/115) 최신 CI 11/11 성공 후 main `fc2f702` 병합, [동결 원본](games/ce/original-program-900s-summary.json). 다음 원본 CPU/Base 실제 구매 및 Reboot 목표.
- [ ] **AD 첫 차원 이후 실제 Vue 구매·다중 차원 장기 경제**: 원본 첫 실제 Dimension1 UI 구매 #90 이후 확장 필요. 게임 루프 가상시계로 관측한 시각과 실제 벽시계 데이터를 동일시하지 않기.
- [ ] 여섯 게임 전역 성장 최적화·오프라인·모든 계층/버전/구매행동·독립 M3 인증 근거 확보. 현재 **범위 제한 E4/M3 2구간/전체 게임 인증0/엄격 자동 밸런싱 적격0** 유지.


## 2026-12-14 추가 완료 항목 — 원본 UI 성장과 파생 분석 분리

- [x] IMR Rank/Muscler 6정책 100게임초 원본 Chromium DOM: #88.
- [x] DD 최초 Gold/Miner/Dragon 600초 5정책 및 1200초 3정책 고정 원본: #89, #92. 1200초 3,600개 1초 원본 스냅샷.
- [x] AD 원본 새 플레이어 첫 Antimatter Dimension 실제 DOM 클릭과 생산: #90.
- [x] CE 원본 33ms 프로그램 5정책 89.1게임초: #93.
- [x] 원본 검증 범위 조건 질의, 4게임 16정책 계보/파레토, 60초 DD 유동성 교차: #91, #94, #95, #96, #98, #100.
- [ ] 원본 180~3600초 성장 구간/구매 정지 시점 추가 검증·CI 병합; 원본 저장/오프라인, 상위 해금, 전체 게임 성장 정합성은 별도 목표.
- [ ] M3 인증을 새로 승인하려면 원본 정상 경로·독립 원본 참조 대조·오차 한계 증거 필수. 미완료 브라우저 실험의 M2→M3 자동 승격 금지.


## 2026-12-14 원본 성장 실험 추가 확정

- [x] IMR #88 원본 DOM Rank/Muscler 6정책·600 스냅샷, CI 성공, main `d32cc18`.
- [x] DD #89 원본 Gold/Miner/Dragon 5정책·3,000 스냅샷, CI 11개 성공, main `4ba2937`.
- [x] 위 두 M2 결과의 목표별 분석·결측 보수 처리: [보고서](reports/native-policy-two-objective-frontiers-20261214.md), [JSON](growth-models/native-policy-frontiers.json), [테스트](tests/test_native_policy_frontiers.py). 인증 2구간·자동 밸런스 적격0 불변.
- [ ] DD Alchemy 정상 진입, IMR Rank2/저장 복귀, Shark 세 번째 Prestige, TPT 오프라인 생산 검증.


## 2026-12-14 이번 턴 최종 인수인계 — PR #83·#84·#85·#86·#87 병합

- **전체 CI 8/8 확인 후 main 병합**: [#83 TPT 고정 GitHub 원본 첫 두 P E4/M3](https://github.com/ball7847/incrementalheesoo/pull/83) `6cafbafaed0e26b2d433c295a73741f04069afca`; [#84 Shark 원본 두 번째 Prestige 실제 UI](https://github.com/ball7847/incrementalheesoo/pull/84) `2d6ef2da765a225be372b687b24a51b6089e7def`; [#85 E4/M3 정확히 두 인증 구간 데이터베이스](https://github.com/ball7847/incrementalheesoo/pull/85) `108d58616c02f0ebc2af32d5d176ff823407aea4`; [#86 TPT 원본 save/load/reload/두 번째 P](https://github.com/ball7847/incrementalheesoo/pull/86) `827b52cd3e5a098b9c587daa5a40d2fcd858ab1c`; [#87 IMR 전체 원본 Chromium Rank 비교](https://github.com/ball7847/incrementalheesoo/pull/87) `2c51755ac3414757ce9246ee0041c00b5edbf3d2`. 모두 병합 완료, 미병합 PR #84/#87이라는 아래 이전 진행 기록은 역사적 상태이며 현재 유효하지 않음.
- **Shark 첫 두 Prestige 원본 결과**: 첫 UI 리셋6387.1 가상 게임초·Shard1 지급; 첫 Shard 즉시 p1 구매 시 +2105.7초에 두 번째 가능·+2105.8초 실제 UI 리셋, 누적 Shard2와 p1Lv1 유지. 첫 Shard 저축은 +3600초까지 다음 Prestige **미관측(null)**, 실제 소요를 추측하면 안 됨. [고정 JSON](games/shark/second-prestige-browser-summary.json) · [원본 보고서](reports/shark-second-prestige-source-native-20261214.md). 해당 두 회차 성장 실험은 정책·가상 시간 한정 M2, 별도 M3 인증이나 자동 밸런싱 적격 증가는 아님.
- **TPT 고정 GitHub 원본 검증**: 실제 Vue UI 첫 P·p11·두 번째 P 10.05/12.05초 및 p11 미구매 25초 내 미관측. 47개 참조 체크포인트로 범위 제한 E4/M3 인증. 원본 save/localStorage→5초 reload→10.05초 두 번째 P와 상태 보존까지 추가 실측. 오프라인 생산은 원본 설정으로 끄고 저장 복원만 검증. 공개 배포와 고정 GitHub index.html SHA 차이(13/14 동일) 명시.
- **IMR 새 브라우저 검증**: SHA46 고정 원본 새 시작 Chromium 20Hz 두 정책 90초씩, 첫 Rank 허용/원본 함수 reset 5.10초, 기존 VM5.05초보다 정확히 50ms 늦음. 방치 90초 Mass≈180, Rank1 정책 Mass≈84.9, Rank 정책의 최대 잔액 상대오차5%. [동결 요약](games/imr/first-rank-browser-90s-summary.json), [보고서](reports/imr-first-rank-original-chromium-20261214.md). 아직 실제 Rank DOM 버튼 클릭·저장·오프라인 미검증(M2).
- **확정 집계**: 조사대상6게임, 정규화2551·수식47, 기존 제한적14성장 구간·72정책·34비교쌍 **그대로 유지**. 독립 E4/M3 인증 **2개만**([검증 인덱스](growth-models/verified-m3-segments.json)); 전체게임 E4/M3=0, 엄격 자동 밸런싱 적격0. 인증 인덱스 재현 `python growth-models/verified_m3_catalog.py --check`.
- **다음 최우선**: IMR 실제 Rank UI·Muscler0/1/3/5 구매 정책과 후속 Rank, Shark 두 번째 Prestige p1 구매 지연/다른 Shard 강화·세 번째 리셋, TPT 오프라인 설정 켜고 저장/복귀 및 해당 보상 경계, CE 정상 Reboot/RP→Quantum, DD 초기 Gold→Alchemy/Platinum 실제 전체 원본 브라우저. 미검증 목표시간·정책 최적성·수익률을 단정하지 말 것.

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

## 2026-12-11 최신 우선순위 — 정상 원본 브라우저 성장 구간과 리셋 직후 투자

- **병합·전용/공통 CI 검증 완료**: [#74 Shark 첫s2 E4/M3 단일 성장 구간](https://github.com/ball7847/incrementalheesoo/pull/74), [#75 Shark 첫Prestige 3600초 미도달 2정책](https://github.com/ball7847/incrementalheesoo/pull/75), [#76 6387초 첫 Prestige UI/리셋](https://github.com/ball7847/incrementalheesoo/pull/76), [#77 3게임 투자 패턴 4종](https://github.com/ball7847/incrementalheesoo/pull/77), [#80 600초 페이싱 체크포인트](https://github.com/ball7847/incrementalheesoo/pull/80), [#79 TPT 첫 P·p11 원본 Chromium 함수 실행](https://github.com/ball7847/incrementalheesoo/pull/79).
- **확정 원본 수치**: Shark 새 플레이→첫s2 188.2 가상 게임초(E4/M3 구간 1개), 첫 Prestige 원본 누적 Fish 1e36 달성 **6387.0초** 및 실제 UI 리셋 **6387.1초**, 보상 Shard1. 600초×10 원본 생산 체크포인트 고정·회귀 검증. 실제 인간 평균 및 모든 정책 최적성 미검증.
- **[PR #81](https://github.com/ball7847/incrementalheesoo/pull/81) — Shard 저축 vs p1 재투자**: 독립 신선한 원본 Chromium 두 경로, 같은 6387.1초 리셋 후 120초 투자. 첫 CI 성공: Shard 저축 누적 Fish363,319·Fish/s9920 / 즉시 p1 구매 누적 Fish6,704,885.4·Fish/s107136(누적≈18.45배, 생산률10.8배). 2정책×12체크포인트 고정. **최신 회귀 및 공통 CI 성공 확인→main 병합**, 그 전까지 미확정 작업.
- **[PR #82](https://github.com/ball7847/incrementalheesoo/pull/82) — TPT 2회 원본 실제 UI 리셋**: 첫 Prestige 버튼→Begin 업그레이드 버튼→두 번째 Prestige 버튼까지 실제 Vue UI에서 클릭해 10.05초(즉시 p11)/12.05초(2초 지연)에 재프레스티지 성공, p11 미구매는 25초 내 미도달. 13/14 웹-커밋 해시 일치, `index.html` 차이 명시. 고정 소스 스냅샷·CI 확인 후 병합, E4/M3 구간 인증은 별도 엄격 평가.
- **안전/등록**: 원래 6게임·14개 부분 모델 구간·72정책·34비교쌍·정규화 2551/대표 수식47 유지. **엄격 자동 밸런싱 적격0**, 원본 E4/M3 인증은 처음→첫s2 **단일 구간1개**. 그 외 독립 원본 브라우저·후속 환생은 M3 후보/제한 M2로 표기, 사용자 게임에 숫자 자동 채택하지 않는다.
- **다음 최우선**: #81·#82 CI 확인 및 병합→첫 Prestige 직후 p1 투자 시점을 더 세분화·2회차 Prestige 실제 경로→TPT 브라우저 저장/오프라인/다른 초반 계층/50ms 캐시 지연 분기→CE 정상 Reboot/RP, DD Gold→Alchemy/Platinum 전체 원본 정상 시작의 독립 브라우저 대조→AD·IMR 초기 정상 성장 확장.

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


## 2026-12-11 DD Stage2→Stage3 실제 원본 장기 전이 (PR #57)

- [x] 앞선 16시간 원본 정책의 모든 32개 공통 체크포인트와 구매 이벤트를 보존하고 최선 정책 48시간 연장.
- [x] Stage2 시작 후 119,709초, 전 모델 초기화 이후 134,109초에 Gold 1조 도달과 `upgradeDragon(2)` 실제 구매·1조 차감을 확인.
- [x] Stage3 이후 48시간 종료 Gold1.272조, Fire/s 2.8687억, 원본 소스 조건부 생산 효과 관측.
- [ ] DD Alchemy/Platinum·전체 loop·실제 초기 상태 연결 및 원본 브라우저 대조 후 M3 판정; 현재 M2 주입 모델임.





## 2026-12-11 CE 원본 Quantum 보상·초기화 분기 (PR #59)

- [x] SHA 고정 원본 calcQuantumLabGain/quantumReset/quantum을 상태 주입 두 재화 조건에서 실제 실행하고 전후 JSON 고정.
- [x] 함수 분리 확인: quantumReset() 단독은 Money/RP만 초기화·Lab0, 원본 quantum()은 기본 조건 Lab1/q36 보유 조건 Lab3 지급, 재화0으로 초기화 및 q36 보존.
- [ ] 초기 정상 Reboot→RP/Money→Quantum 도달 경로, 원본 브라우저·저장 대조 전에는 M3·자동 밸런스 투입 금지.


## 2026-12-11 CE Quantum 이중 재화 요구 조건 (PR #58)

- [x] 고정 공식 원본 calcQuantumLabGain()에 Money 8×RP 8×Quantum36 보유 여부 2 = 128개 경계 주입 상태 실행·동결.
- [x] 1e100 Money·1e11 RP 기준 Lab1, 1e120 Money·1e13 RP에 q36 Lab3을 원본 함수로 확인.
- [ ] 실제 Reboot→RP 연구/수급→Quantum 진입과 원본 quantumReset()의 전후 상태/시간축을 연결하여 M3 조건을 검증.



## 2026-12-11 DD Stage2 이후 16시간 원본 함수 연장 (PR #55)

- [x] 이전 4시간 원본 32개 겹침 관측값·구매 이벤트와 단위 문자열까지 일치시킨 4정책×16시간 실행.
- [x] Stage3 요구 Gold 1조에 4정책 모두 미도달: 최고 Fire1 보유+2/4/5 정책 Gold 3833.7억, 종료 생산 약916만 Gold/s.
- [ ] 가장 앞선 정책의 이후 16~48시간 연장과 실제 Stage3 호출·리셋 생산 영향 검증; 이전 축소 시작 상태 및 M2 제한 유지.


## 2026-12-11 IMR 동일 Rank 정책의 목표 시간별 투자 역전 (별도 PR)

- [x] 기존 90초 원본 VM 자료의 첫 Rank5.05초 공통 정책 3개를 분리해 매 1초 90개 목표 관측을 비교. 구매 0회→1회(26초)→3회(46초) 최상위 잔액 정책 전환.
- [x] 소스/초기상태/20Hz/단위시간/결측 방지 재분석 코드·파생 JSON·CI 검사 추가. 새 원본 경로/새 성장 구간/M3 승격은 주장하지 않음.
- [ ] IMR 정상 20Hz UI/전체 엔진과 실제 Rank 보상·두 번째 Rank까지의 성장·스케일링을 대조하여 전체 경제 목표로 확장.




## 2026-12-11 TPT 원본 초기 p11 시계 민감도 (별도 PR)

- [x] 동일 고정 원본 초기 5정책을 0.05/0.1/0.5초 스케줄러로 대조하고 기존 0.5초 결과를 전체 동등성으로 보호.
- [x] 최초 둘째 P 경과 시각의 0.1초 지연 사례 및 JSON·CI 검사 기록. 기존 M2와 브라우저 미검증 한계 유지.
- [ ] 0.1초 반복 Decimal 적립, 구매 임계값 등 경계의 원인을 독립 함수별로 분리하고 원본 browser/정상 tick과 대조.



## 2026-12-11 PR #51 원본 검증·첫 Prestige 회복

- [실제 실행 결과 및 재개 명령](reports/shark-prestige-native-recovery-20261211.md). 기존 CI 실패를 재현하고 s1→s3 캐시 지연, 긴 dt의 Decimal 구매 경계 불일치를 수정했다. 모든 calc(0.1)을 유지하고 고정 캐시만 생략한다.
- 원본 첫 Prestige: 상한600 **3052.4초**, 상한400 **3839.3초**, 상한300 후 재투자 **5122.2초**; 상한300은 7200초 미도달. 기존 산술 예측의 3052.2/3839/5121.9는 캐시 수정 전 이력이다.
- 실제 리셋 보상1, Fish/레벨/s1~s4 초기화, p1 비용1·생산효과3. 다음 Prestige는 첫 Shard 저축 **3052.4초**, p1 투자 **1238.3초**. 회복 기준별 시간은 보고서/JSON에 분리했다.
- 원본 관측은 `prestige-native-sparse-samples.json`, 회복은 `prestige-recovery-samples.json`, 축소 모델은 별도 유지. Python84 통과. 전용 CI는 네 정책을 매 틱 전체 원본 참조와 대조하며 전체 CI 성공 후 병합한다.
- M2/E3 범위. 원본 기존14구간/72정책/34쌍·정규화2551·수식47·M3=0·자동밸런스 적격0 유지; 신규 별도 실험을 합산하지 않았다.
- 다음: 정상30FPS/같은 행동예산 참조 및 TPT P→p11→둘째 P 독립 원본 확인. 반복 Prestige의 목표보상/시간주기 최적화와 Core는 미완료.


## Shark 첫 Prestige 후속 (2026-12-11)
- [x] 원본 초기 자료의 축소 산술 재생 및 s1 상한·행동 시계 민감도 계산·저장.
- [ ] 전용 CI의 희소 원본 실행, 320초 prefix 및 목표/리셋/p1 대조 확인. 실패하면 원인 수정. [보고서](reports/shark-prestige-projection-20261211.md).
- [ ] 원본 검증 성공 시 별도 스냅샷 고정 및 실제 첫 Prestige 이후 회복·두 번째 리셋. 자동 밸런스 게이트는 변경하지 않는다.


## 2026-12-11 Shark 첫 s2 실제 구매 320초 구간

- [x] SHA 고정 원본 10Hz·240초 2정책 원본 결과 동결: s1 반복 투자 시 Lv.6 정체·s2 미도달
- [x] 10Hz·320초 3정책에서 s1 중단·저축 시 **실제 s2 첫 구매** 188.2초/284.2초에 관측, 240초 동일 분기 체크포인트 재현
- [x] 14번째 M2 성장 구간·34개 정책 비교·목표시간 첫 s2 선택기·CI 고정 검증 연결
- [ ] 기존 30FPS와 10Hz의 Fish 잔고 차이 54.84% 원인을 구매·생산·적립 주기별 원본 상태로 분해
- [ ] Lv.9 이후 Lv.15/s3 및 첫 Prestige 1e36에 필요한 원본 연구/강화 의존성 연결, 독립 정상 플레이(M3) 대조


## 2026-12-11 목표시간 정책 선택 프로토타입

- [x] CE/DD/Shark의 기존 M2 원본 부분 성장 정책 중 목표 마감시간 및 동일 시작 상태를 충족한 관측 후보 검색 CLI 구현
- [x] 결측 목표, 다른 초기 Fire1 주입 상태, 비유한 목표 기한, 미확인 입력 횟수 자동 차단 및 CI 회귀 테스트
- [ ] **핵심 검증 목표:** 게임 하나의 독립 정상 플레이 참조(M3)를 확보하고, CLI 선택 결과를 동일 기초 조건의 원본 이벤트 시각으로 교차검증
- [ ] 사용자 게임의 목표시간·기획안이 주어지면 기존 `balance fit`에서 수치 생성 및 민감도 검증으로 연결하되 승인 전 신규 수치 확정 금지


## 2026-12-11 Shark 연속 성장 후속 과제

- [x] 기존 42초 원본 체크포인트를 보존한 120초 Shark 레벨/s1 정책 원본 실행과 샘플 고정
- [x] 첫 Lv.5, Fish/s, 구매 횟수 및 첫 Prestige 미도달을 13번째 성장 구간으로 표준화
- [ ] **Shark**: 첫 Prestige 전에 필요한 연구·추가 업그레이드의 원본 해금·구매 정책을 연결하여 실제 도달 가능한 다음 구간을 선정. 120초 정책의 Prestige 미도달을 전체 게임 불가능 판정으로 바꾸지 않는다.
- [ ] **Shark**: 240초 원본 VM 초과 비용을 피하도록 원본 실행 체크포인트와 검증된 상태 재개 구간을 연결하고, 저장/오프라인·조건부 자동화를 분리 대조.
- [ ] 첫 Prestige 실제 원본 재시작 전후의 보상·지속 효과·회복시간을 M2에서 M3 조건으로 차례로 검증.


## 전환 방식 우선 실행 백로그 (2026-12-11, 향후 작업 기준)

운영·검증 기준: [성장 모델 중심 마이닝 가이드](docs/growth-model-first-mining.md), [지표 계약](comparisons/metric-contracts.md).

- [x] 원본 증거 E0~E5 / 성장 모델 M0~M5 단계, 공통 지표, 구간별 완료 기준을 문서로 확정
- [ ] 6개 게임별 **동등 목표 이벤트 1개 이상**을 정의하고, 기존 실험의 start_state_provenance/E/M/빠진 함수/참조 대조 여부를 감사
- [ ] **DD** 30분·4시간 기존 모형을 구간 템플릿으로 이관하고, 정상 UI 해금과 원본 전체 적립/생산, Stage2 이후 Stage3 및 Fire 강화2/4/5의 반례 대조
- [ ] **TPT** 실제 `rowReset`+`doReset`+`layerDataReset` 연쇄·첫 프레스티지 후 회복 시간 검증; 기존 28개 메서드 개별 실행과 종단 검증을 분리
- [ ] **CE** 초기 프로세스/두 통화 비용→Quantum 전환의 원본 연속 상태·기준선·성장 시간 검증
- [ ] **Shark** 첫 Prestige→반복 Prestige→Core의 실제 생산·보상·재투자·자동화 시나리오 비교
- [ ] **IMR** 첫 Mass 리셋의 정상 도달 경로와 원본 Decimal/스케일링 구간 비교, 비유한 비용은 별도 관리
- [ ] **AD** 저티어 Dimension 생산 사슬→Galaxy/Infinity의 정상 구간 재현과 자동구매 전후 시간 검증
- [ ] 실제 정상 도달 가능한 게임 구간 1개를 최초 **M3**로 승격하는 경우 참조 원본 체크포인트와 오차·범위를 명시하고 CI 재현
- [ ] 적법하게 비교 가능한 동일 이벤트/지표의 게임 간 쌍을 구축하고, 원본 패턴과 새 게임 적용 가설을 분리
- [ ] 최초 새 게임 수치 밸런스 제안은 사용자 목표 시간·행동 빈도·보상 곡선에 대한 가설과 민감도 검증을 포함; 사용자 승인 전 확정 금지

> 위 체크는 **향후 실행할 작업**이며, 기존 2,551 정규화 및 47개 공식·2,606 TPT 격리 호출을 M3 또는 자동 밸런스 완료로 승격하지 않는다.

---


- [x] Calculator Evolution에서 배열·UI·수치 함수 연결 자동 추출 및 초기 경계·시뮬레이션
- [x] Prestige Tree Rewritten과 DodecaDragons의 인벤토리, 핵심 공식 표본, 초기 진행, 수치 차이 기록
- [x] Shark·IMR의 전체 첫 번째 스크립트 집합으로 레지스트리 조사, 대표 수치 함수와 초기 진행
- [x] AD 고정 원본의 선언형 후보, 주요 공식 검증과 초기 Dimension 실험
- [x] SQLite 통합 조회와 버전별 근거, 관계·커버리지 감사
- [x] 신규 밸런스 CLI, 민감도, 시간 역산, 초기 설계 가이드
- [ ] CE 개별 업적 보상과 조건, 모든 연구 비용 및 적용 순서, Quantum/Singularity 자동화와 Infinity 유지 정책을 독립 대조
- [ ] TPT의 모든 layer 콜백과 의존성을 정규화하고 단계별 리셋·오프라인 전이를 검증
- [ ] DD 중앙 스크립트의 전역 상태·초기화·UI 해금을 연결하고 공개 Save Bank의 단계 재현
- [ ] Shark·IMR의 제약 순서, 중첩 스케일링, 실제 구매·리셋, 후기 해금 후보에 대응하는 레코드 작성
- [ ] AD의 보존·저장 이전·자동화, 모든 상위 차원 및 후기 시스템 대조
- [ ] Classic 1.2의 정적 계층과 후반 캡 대조를 추가하고 Rewritten과 별도 버전으로 비교
- [ ] 확인된 모집단의 전수 집계를 기록하고 후기 진행·해금·민감도와 통합 결과를 재검증

- [x] Shark 초기 Core/Humanoid/BH 및 Solar 조건부 리셋 26개 격리 시나리오와 자동화 10개 구매·해금 테스트 작성
- [ ] Shark Black Hole 후기 조건에서 최종 보존 행렬을 확대하고 실제 연속 플레이 체크포인트를 확보

- [x] Shark Prestige/Core 누적 재화 문턱·p4·Shark20 상태의 58개 지급 함수 표본 작성 및 원본 대조
- [ ] Shark 첫 Prestige 이후 실제 경과 시간과 반복 보상 정책, Core 진입까지의 실제 플레이 궤적 연결

- [x] DD Gold 0~2000, Platinum 보정 3종에서 원본 Miner 개별·일괄 구매 6,003개 초기 상태 비교
- [ ] DD 광부 구매 정책 불일치의 실제 틱·클릭 정책별 성장 시간 및 다른 생산 시설 해금 영향 정량화

- [x] DD 실제 `buyMiner`/`buyMaxMiners`와 `produceGold`로 300초·9정책 시간축 비교 및 270개 체크포인트 고정
- [ ] DD 배포 UI 업데이트/생산 계산 주기를 재현하고 Fire·Dragon 해금, Platinum 조달 비용을 포함한 장기 정책 비교

- [x] DD 공식 배포 150ms 생산 갱신 / 500ms Gold 적립을 단일 고정 시계로 대조하고 기존 9개 성장 궤적과 범위 한정 동치 확인
- [ ] DD 타이머 지연·이벤트 순서 민감도, Fire 및 Dragon 단계의 실제 동작·정책 효과 검증

- [x] TPT Rewritten addLayer 31개에서 동적 콜백 2,116개와 조건·효과 헬퍼 호출 1,165개 정적 인덱스 생성
- [ ] TPT layerShown/doReset/effect/canAfford에 대해 실제 원본 실행 상태를 구성하고 최초 검증 가능 조건들을 점진적으로 확장

- [x] TPT 초기 계층 layerShown 15종 × 상태 7개를 공식 원본 함수로 직접 실행하고 105개 결과 고정
- [ ] TPT 실제 초기 정상 진행 및 고급 layerShown/canReset/doReset 결합 상태 검증

- [x] TPT 31개 계층의 layerShown을 17개 가상 해금 상태에서 527회 원본 실행, 초기 a·sc·ab 조건 확인
- [ ] TPT doReset 단계별 keep 행렬과 canReset 경계(가상 상태 vs 정상 진행)를 원본 실행으로 검증

- [x] TPT p/t/e/s/m 원본 doReset 1,040회 실행해 layerDataReset 호출과 보존 목록 확인
- [ ] TPT 다른 doReset 계층과 실제 layerDataReset 필드별 보존 검증, 후반/오프라인 전이 정합성 비교

- [x] TPT Space 계층 원본 layerDataReset까지 통합하여 q2 보존 조건별 최종 필드 8개 실험
- [ ] TPT 실제 전 buyables 등록 및 다른 계층 전체 rowReset 전파와 저장 마이그레이션 검증

- [x] DD Fire 강화 6개 native single/bulk × 16 초기 Fire 잔액, 총 96개 실험 및 Fire 500 정확 비용 경계 기록
- [ ] DD Fire 실제 생산·Dragon unlock과 강화 6종 구매의 장기 성장시간 연결 및 기하급수 역산 오차 확장

- [x] DD Dragon 업그레이드 10단계 및 Dragon/Fire 해금 37개 원본 구매·비차감 경계 검사
- [ ] DD 실제 UI 단계별 해금 흐름, Fire 생산 및 Dragon 레벨 시간 성장과 연결된 정상 플레이 시뮬레이터 확장

- [x] DD native Gold/Miner/Fire/Dragon 초기 해금 8정책 × 1800초를 결합한 480개 시각 체크포인트 검증
- [ ] DD 광부 구매 중단 저축 경로에서 실제 Adult Dragon 진입 및 Fire/Gold 생산 분기 원본 실행, 이후 다양한 Fire 강화 정책 비교

- [x] DD 광부 구매를 Fire 탭 해금 뒤 중지하는 저축 정책으로 4시간 내 Adult Dragon 원본 Stage2 및 ×100 Fire 생산 분기 도달
- [ ] DD 기존 전체 구매·성체 저축 정책의 교차 투자 및 Fire 강화2/4/5·Dragon Stage3 경로, 실제 UI·비동기 저장·오프라인 비교

- [x] TPT doReset 28개 전체 소스 AST의 보존 콜백/조건/직접 플레이어 상태 쓰기 지도 작성
- [x] TPT b/sb/sg/ss/hn/ma/mc/ne/id/c 10개 콜백 추가, 630개 원본 분기 상태 실행 및 id+4 포인트 경로 확인
- [x] TPT 나머지 13개 리셋 콜백 936회 원본 호출에서 직접 player 필드 변화 및 row 조건 확인
- [ ] TPT r/n/ge/h를 실제 layerDataReset과 연결해 최종 필드 값·전체 rowReset 종단 검증

- [x] 전환 후 기존 6게임의 성장 실험을 12개 M2 부분 구간/65 정책으로 분류(기존7+Shark42초1+TPT25초1+IMR90초1+DD Stage2 이후 4시간1+CE CPU/Base240초1)하여 provenance/종료 이벤트/미도달/생략된 시스템을 기록
- [x] 같은 목표·구간 내 비교 29쌍을 지표 계약에 따라 계산하고, 미도달 9쌍을 null로 보존, Python/Node 재현 테스트 연결
- [ ] 최소 1개 구간의 원본 정상 도달/체크포인트 독립 대조를 확보하여 **M3** 판정 가능성 검토
- [ ] 각 게임별 정책 변형뿐 아니라 전·후 리셋·자동화·실제 원본 구매 효과까지 이어지는 성장구간 구축

- [x] TPT 원본 `rowReset`와 8개 초기 계층의 원본 `doReset`, 실제 `layerDataReset`·초기화 원본을 통합해 24개 전후 저장필드 상태 검증
- [ ] TPT 원본 전체 `doReset` 입구·`canReset`·gain과 초기 point 생산·리셋 후 회복시간을 연속 실행해 M3 후보 진입

- [x] TPT p 최초 Prestige 원본 `getResetGain/canReset/doReset/sc.js` 11개 요구·보상 경계 검증(10→1, 40→2 등)
- [ ] TPT p11 업그레이드 원본 구매·초당 점수 생산·첫/둘째 정상 Prestige·원본 UI 대조를 연결하여 시간 모델 완성 검토

- [x] Shark 원본 VM 42초 3정책에서 s1 1회/반복 구매와 Fish 잔고 첫 역전/미도달, 생산량·지출 결과 검증
- [ ] Shark 첫 Prestige와 Core까지 원본 구매/수익/리셋/회복 시간을 연결해 42초 단기 유동성 결과의 정책 범위를 확대

- [x] TPT 원본 초기 Points10→첫 P1→p11 실제 비용/구매·1 Points/s 생산→두 번째 P를 25초×5정책으로 연결하고 제한/미도달 별도 기록
- [ ] TPT 첫 p11 성장 구간에 원본 브라우저 tick/updateTemp/업적·마일스톤과 독립 플레이 경로 대조를 추가해 M3 검토

- [x] IMR 원본 VM 90초 첫 Rank·Muscler 0/1/3회와 Rank 지연 등 5정책, 2개 정책의 Mass 잔액 역전 검증
- [ ] IMR Rank2 이후 정상 해금/리셋/스케일링, 첫 자동화·상위 보상 연결 및 원본 브라우저 대조

- [x] DD Stage2 기존 4시간 주입 상태에서 Fire2/4/5 실제 원본 구매와 생산 분기를 결합해 14개 후속 4시간 정책·1,680 체크포인트 및 단기/장기 Gold 목표 정책 역전을 검증
- [ ] DD Stage3 Gold1조 미도달의 누락된 원본 Alchemy 해금·Platinum 전환/효과, 전체 생산 루프·UI 해금과 150/500ms 시간 정책을 연결해 정상 플레이 기반 M3 가능성 평가

- [x] CE 초기 원본 33ms·240초 상태에서 CPU↔Base 선구매·우선 저축·단독·미구매 5정책과 복합 목표 시간 7.128초 차이 검증 및 공통 레지스트리 반영
- [ ] CE 원본 CPU/Base 이후 Reboot·Research Point·Quantum 해금과 정상 UI 입력·체크포인트를 연결해 유의미한 장기 목표 시간 완성

## Shark 첫 Prestige 해금/첫 구매 게이트 실행 감사

- [x] s1·s2·s3 해금 레벨과 비용 99/100/101%의 원본 구매 경계 18상태 고정
- [x] 누적 Fish 1e35·1e36·1e37·1e40의 Prestige 해금·지급 4상태 고정
- [ ] 신규 120초 성장 기준에서 **Lv.7 정상 연속 도달 및 s2 실구매**, 이후 Lv.15 s3, 누적 Fish1e36 첫 Prestige를 단계별 원본 궤적으로 연결

