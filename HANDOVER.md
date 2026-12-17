# 작업 재개

## 2026-12-17 최우선: PokeTree 포켓몬 효과 설계·구매 정책 개선

[PokeTree 다음 대화 인수인계](integrations/poketree/pokemon-effects-next-session.md). 3,600게임초×5정책×8시드=40회에서 TL 우선·LL 우선·균형 투자 세 정책이 모두 TL13/LL10/RL18에 수렴. **포켓몬 고유 효과는 미승인 후보**, 기존 연구용 구매 정책에 목표 저축 로직이 없어 실제 전략 차이를 검증하지 못했을 가능성. 우선 저축형/ROI형/영향력형/에너지 병목형 정책을 독립 구현하고 의사결정 궤적을 검증한다. 사용자 승인 없이 실제 게임 효과·비용 수치 변경 금지.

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


## 2026-12-15 최신 연속 개발: #215~#229 기능/원본/CI/병합 지침

[최신 인수인계·실행 예제·후속 병합 순서](docs/latest-growth-structure-engine-handover-20261215.md)에서 #215~#229를 확인. 과거 PR 미병합 표시는 과거 시점 기록이며 최신 GitHub HEAD와 10개 CI를 조회할 것.
---

## 2026-12-15 신규 A/B/C 통합 설계 포트폴리오

[실행 및 인수인계](docs/structural-design-portfolio.md): 기존 정의 변경·신규 콘텐츠 추가·혼합안을 여러 정책과 반복 환생 목표로 평가하고 단일 변경 제거 실험을 수행한다. 가상 경제이며 원본 증거 수준을 승격하지 않는다. 최신 PR/CI 및 병합 상태를 확인한 후 실행한다. 다음은 후보 생성 문법과 자율 환생 정책, 원본 source-tagged 규칙 연결이다.

---

## 2026-12-15 원본 Shark 자동화 시계·비선형 폴백·하드캡 최종 실물

[원본 SHA 고정 Clock/Buy 비용·범용 엔진 적용 경계·PR #202~#208 및 다음 개발 순서](docs/shark-clock-composite-handover-20261215.md)를 기존 진행 문서보다 먼저 확인한다. Shark 원본 자동화 speed-level 구매/토글/트리거는 범용 유료 purchase_action 자동화와 **서로 다른 메커니즘**이다. 전체 CI 10/10과 main 병합 결과를 매번 재확인한다.\n
---

## 2026-12-15 최신: 하이브리드 성장구조 엔진 및 체크포인트

이전 작업의 역사적 PR 메모보다 최신 [하이브리드 엔진·원본 해금·체크포인트·UI 인수인계](docs/hybrid-structure-engine-handover-20261215.md)를 먼저 확인한다. PR #198·#199는 반드시 최신 HEAD/전체 CI를 확인하고 검증 완료분만 병합한다.

---


## 2026-12-15 추가 개발 인수인계 — PR #181~#189

[**최신 원본 6게임 핵심 구조 마이닝·통합 성장 엔진·미지원 범위 및 우선순위**](docs/p1-p9-mining-engine-handover-20261215.md)를 기존 #167~#180 인수인계보다 먼저 읽는다. PR #181~#189의 최신 HEAD/전체 CI·병합 상태를 확인하고, 검증되지 않은 원본 규칙을 임의로 범용 엔진에 매핑하지 않는다.

---

## 2026-12-15 최신 엔진 개발 인수인계

가장 먼저 [P1~P7 실제 구현/남은 증거/PR 상태 가이드](docs/whole-game-engine-development-status-20261215.md)를 확인한다. PR #167~#179의 신규 파일·미지원 범위·최신 검증/병합 여부를 **HEAD 기준 재조회**하고 이어서 작업한다. 아래 과거 특정 PR의 미병합 표시는 역사적 스냅샷이다.

---

## 2026-12-15 최신 인수인계 — 최종 목표·마이닝 원칙·개발 순서 개정 (최우선)

**작업을 이어가기 전에 반드시 읽을 것:**
1. [**최종 목표·필수 기능·구조 규칙·정확성·증거 계약**](docs/whole-game-growth-design-objectives.md)
2. [**P0~P10 개발 순서·의존성·각 단계 완료 조건**](ROADMAP.md)
3. [**현재 실행할 PR 단위 작업 목록**](TASKS.md)
4. [**사용자 확정 기술적 의사결정**](DECISIONS.md)

### 사용자와 확정한 목적

최종 제품은 원본 증분형 게임을 일일이 복제하는 도구가 아닌, **사용자가 주는 게임 경제/기획과 목표 성장시간을 기반으로 기존 값과 신규 콘텐츠를 함께 설계하는 범용 전체 성장구조 설계 엔진**이다. 마이닝한 원본 6게임에서 **경제 공식·효과 순서·상호 의존·레이어 해금/진행·자동화·환생 보상·연쇄 초기화/보존·마일스톤·오프라인/시간 규칙**을 검증된 형태로 추출하고, 새로운 게임 구조에 적용 가능한 효과/조건 패턴으로 정규화해야 한다.

- **원본 모든 구매시각을 재현하지 않는다.** 첫 구매, 중요 강화, 자동화/레이어 해금, 대표 환생/마일스톤 및 성장 정체/엔딩 전환 **일부만** 같은 시작 상태·정책·시간축에서 대조한다. 대표 공식·경계·효과 순서 정확성은 유지한다.
- 사용자는 **Shark Incremental 실제 1회차 엔딩까지 현실 28일이 걸렸고 가장 효율적인 플레이는 아니었다**고 명시했다. 방치·게임 종료 시간이 포함되어 있어 **최적 시간/활성 게임초/모델 기본 목표**로 추정/보정 금지.
- 게임초 기준 수일~수주의 긴 경로는 **안전한 이벤트 기반 계산/해석 가능한 구간 점프/필요한 구간 정밀 폴백**으로 설계한다. 시간 점프는 세부 틱과 오차·이벤트 순서 검증해야 한다. 실제 현실시간 추정에는 플레이·방치·오프라인 입력이 필요하다.
- 자동화는 **해금 조건/시각, 구매 가격/시각, 실제 활성/효과 시각, 실행 주기·대상·우선순위, 수동 조작 부담·성장시간 변화**까지 신규 콘텐츠로 추천한다.
- 신규 레이어/환생/마일스톤은 **선행 구조/해금·진행 시각, 새 재화, 첫/반복 리셋 보상과 유지·조건부 보존 행렬, 마일스톤 영구 효과, 엔딩 시점**을 함께 설계한다.
- 기존 값 수정 A / 신규 콘텐츠 B / 혼합 C를 다정책·다목표·양방향 시간 창·ablation·다른 콘텐츠 구매 지연/비효율 기준으로 검증한다.
- 사용자 미승인 수치/신규 규칙 임의 확정 금지. 원본 게임 코드는 읽기 전용. 부분 원본 검증을 전체게임 인증으로 승격 금지.

### 기존 구현과 정확한 경계 (PR/레포에서 확인된 2026-12-15 상태)

- #160/#162/#163: 원본 TPT 일부 구간을 근거로 신규 업그레이드 **1개/2개**의 상태 해금, 가격, 배율, 강화 대상, 구매/해금시간, 기존 콘텐츠 구매 영향. 자동화/상위 레이어/마일스톤 신규 콘텐츠 공동 최적화는 아직 없음.
- #164: CE 원본 자료 187레코드, CPU/Base 5정책 관측, **33ms 일정 Money 생산 구간 95개**의 범용 Decimal 계산 대조. 원본 전체 구매·프로그램·리셋 재현 결과가 아님.
- #165: 6게임 원본 마이닝 인벤토리 총 **247레코드/170내부 링크** 구조 감사. 정규화 DB 2,551개 기록과 같은 개념이 아니며 실제 247개 게임 요소를 범용 모델이 모두 실행한다는 뜻도 아님.
- 제한 E4/M3 인증 2개 성장 구간, **전체 게임 인증 0, 엄격 자동 밸런싱 적격 0** 유지. 원본 데이터 실험과 새 사용자 경제 합성 시뮬레이션의 증거 레일을 분리한다.

### 바로 이어서 할 개발 (순서)

1. 실제 6게임의 **자동화/레이어/마일스톤/환생/초기화 및 보존** 원본 규칙·조건·의존성을 마이닝한 비교표와 근거를 보강.
2. 공통 엔진에 **다중 레이어·조건부 보존·자동화 해금→구매→활성** 객체와 안전한 상태 전이 구현. 기존 모델/테스트 하위 호환.
3. **증명 가능한 일정 생산 구간**의 다음 구매·해금·리셋 이벤트 예측과 점프를 세부 틱 기준으로 차등 검증하고 성능 측정; 비선형/시간의존 효과는 폴백.
4. 방치·오프라인·능동 정책, 이후 신규 자동화 및 레이어/환생/마일스톤 후보 생성과 해금시간 추천.
5. 실제 게임 대표 전환점(전수 구매시각이 아님)만 교차검증. A/B/C 혼합 경제 시나리오, 목표시간/기여도/데드 콘텐츠 및 UI 출력 통합.

**인수인계 품질:** PR 본문에 무엇이 실제 원본 자료인지/가상 게임 결과인지, 버전·해시·근거·조건, 실패/미지원 조건, CI HEAD 결과, 최신 본선 병합 여부를 남긴다. 과거 이 문서 아래에 남겨둔 이전 PR 상태·우선순위는 과거 스냅샷이다.

---

## 최신 재개 지점 — 2026-12-15 원본 세 게임 실측 및 범용 설계 엔진

**먼저 [통합 최신 인수인계](docs/growth-design-source-calibration-status-20261215.md)를 읽고 GitHub PR/CI 최신 상태를 확인한다.** 그 아래 2026-12-14 이하 문서의 '열린 PR' 등 상태 서술은 이전 시점 기록이므로 현재 진행 판단에 사용하지 않는다.

- [#136/#139](https://github.com/ball7847/incrementalheesoo/pull/139) TPT 공식 원본 Chromium Vue 3정책 87시점 261수치, 최대 Points 절대오차2e-14 및 이전 한 틱 캐시 원인 확인. main 병합 완료.
- [#137/#141/#142/#143/#144/#146](https://github.com/ball7847/incrementalheesoo/pull/146) Shark 원본 UI 3회 환생의 3정책: 조기 p1 셋째 10598.7, 둘째 후 p1 14880.1, Shard 저축 19161.5 가상 게임초. 조기/지연은 잔여 Shard2로 같고 시간 차이4281.4초; 저축은 잔여 Shard3. 원본 파일 3개 SHA-256 검증, main 병합 완료.
- [#145](https://github.com/ball7847/incrementalheesoo/pull/145) 범용 `policy-frontier`: 새 게임 사용자 입력 경제의 **목표 사건 시점 시간 최소·미사용 재화 최대** Pareto. main 병합 완료.
- [#147](https://github.com/ball7847/incrementalheesoo/pull/147) CE 원본 공식 13파일 SHA 고정 브라우저 실제 CPU/Base shop DOM 5정책, 원본 프로그램 클릭과 구매 시각/239.976초 Money가 부분 VM과 일치; main 병합 완료.
- [#148](https://github.com/ball7847/incrementalheesoo/pull/148) CE 원본 브라우저 5개 파일을 재다운로드하여 SHA-256과 기존 VM 수치를 독립 확인하는 분석 PR. **작성 당시 전용 아티팩트 검증 CI 통과, 나머지 최신 HEAD CI 및 main 병합 결과는 재조회 필요.**
- 다음: CE 상점 실제 구매 직전/후의 자금 회복 경계, AD 복수차원, Shark p1 레벨 추가 투자, 신규 사용자 경제의 목적함수·틱 민감도 일반화.
- 항상 제한 E4/M3 2구간/전체게임 인증0/엄격 자동밸런스 적격0. 합성 모델 통과를 원본 인증으로 승격 금지.


## 2026-12-14 원본 성장 곡선 수치 대조 및 세 번째 Shark Prestige

- **main 병합 완료:** [#136 TPT 원본 UI Points·생산율 87 체크포인트](https://github.com/ball7847/incrementalheesoo/pull/136) HEAD 8/8 CI 통과. 공식 GitHub TPT 1.3.1 SHA `cec9198...` 고정 새 Chromium에서 즉시 p11 22개·2초 지연29개·미구매36개를 측정. 최대 Points 절대 오차 2×10^-14(정책별), 생산율 오차0, 소스 측정 아티팩트 SHA 고정. [실측 보고서](reports/tpt-original-point-curve-20261214.md).
- **main 병합 완료:** [#138 범용 성장 곡선 대조 CLI](https://github.com/ball7847/incrementalheesoo/pull/138) HEAD CI 7/7 통과. `python -m balance compare-curve MODEL OBSERVATIONS --require-within-tolerance`가 같은 시작/정책/틱/단계의 잔액·생산율 오차를 확인한다. [스키마](docs/generic-currency-curve-comparison.md).
- **후속 진행:** [#139 TPT 원본 87체크포인트×3숫자=261개를 범용 CLI로 재대조](https://github.com/ball7847/incrementalheesoo/pull/139). 독립 새 원본 CI에서 261개 수치 일치와 원본 바이트 SHA 확인에 성공했지만 **전체 공통 CI 성공·main 병합 여부는 최신 상태 재조회**.
- **후속 진행:** [#137 Shark 원본 첫/둘째 UI 환생 다시 검증 후 세 번째 Prestige](https://github.com/ball7847/incrementalheesoo/pull/137). 두 정책 `buy-p1`/`save-shard`를 30fps 원본 10Hz 행동으로 새 게임부터 각각 실행, 둘째 리셋 후 추가7200게임초 관측. 세 번째 시각은 CI 확인 전 **추정·확정 금지**.
- 여전히 독립 범위 제한 E4/M3 2구간, 원본 전체 6게임 인증0, 자동 밸런싱 적격0. 사용자 게임의 밸런스 숫자 자동 승인 금지.

## 현재 우선 — 성장 모델과 원본 실측 교차 검증 (2026-12-14)

[최신 원본↔설계 엔진 검증 인수인계](docs/source-to-designer-handover-20261214.md)에서 시작한다. 공식 TPT 1.3.1 원본 Vue UI의 50ms 캐시 지연을 **Chromium 실행·실제 Points·tmp.p.baseAmount·리셋 버튼 상태**로 검증했다. 원본 대응 정책에만 `prestige_gate_mode=source_preproduction_cache`를 선택해 쓰며, 2초 지연 p11 구매는 `policy.action_earliest_at`로 별도 지정한다. [구현 PR #134](https://github.com/ball7847/incrementalheesoo/pull/134)는 현재 HEAD CI·병합을 다시 확인한다. 외부 전체 게임 재현 및 자동 밸런싱 승인으로 일반화하지 않는다.

## 2026-12-14 최신 설계 도구 재개 지점 — PR #124~#127

- 신규 증분형 게임 **설계 CLI**와 원본 6게임 **마이닝 증거**는 다른 검증 레일이다. [신규 상세 인수인계](docs/design-tool-current-handover-20261214.md)를 먼저 읽는다.
- [#124 두 계층 환생 회귀 테스트](https://github.com/ball7847/incrementalheesoo/pull/124): 최신 전체 CI 성공 후 병합. [#125 관측 시간/검열 비교](https://github.com/ball7847/incrementalheesoo/pull/125), [#126 SHA 파일 무결성](https://github.com/ball7847/incrementalheesoo/pull/126), [#127 환생 주기 목표](https://github.com/ball7847/incrementalheesoo/pull/127)는 선행 기능에 의존하므로 최신 CI/병합 상태부터 다시 확인한다.
- 재현 `python -m unittest discover -s tests -v`. 현재 핵심 미완료: 고정 **원본 실제 이벤트**와 신규 경제 모델의 동일 시작 상태·정책·시간단위로 검증된 1개 성장 구간 연결. 테스트용 인위적 경제 성공을 E4/M3로 승격하지 않는다.
- 기존 공식 범위 제한 E4/M3 2개/전체게임 인증0/자동 밸런스 적격0 유지.

## 최신 2026-12-14 원본 마이닝 인수인계 — 이전 상태표 대신 참조

### 실제 main 병합 완료

- DD Gold/Miner 중단·누적 투자 정책과 7목표 비교: #99, #101, #102, #103, #107. 신규 원본 경로는 **Fire/Alchemy #108 → Platinum 3정책 #109 → 성체 Dragon2 #110 → Dragon2×Platinum 3정책 #112**로 정리됐다. Dragon2 첫 구매1955초, Alchemy 해금2250초, 자동 획득 Platinum만으로 Upgrade1 2300초 첫 구매 후20회 상한에 도달하는 원본 경로가 검증됐다. [90개 동결 체크포인트](games/dd/fresh-adult-platinum-3600s-summary.json).
- TPT 원본 Vue P/p11→save(localStorage)→reload 후 offlineProd 2시간 #111 및 30분/1시간/2시간/1000시간/1000시간+1초 #113. `js/utils.js`는 경과를 초로 기록하지만 `js/game.js`는 `offlineLimit*3600000`과 비교하는 단위 오류를 원본에서 재현했다. 복귀 순간에는 3,600,001초 그대로이고 첫 경제틱에서 3,600,000초로 자른다는 점을 구별. [경계 동결](games/tpt/tpt-offline-limit-boundaries-summary.json).
- IMR Rank2 리셋/기본 생산 Muscler 재건 #97, #105, CE 299.97초 원본 프로그램 #106, DD 7정책 파레토 #107도 각각 당시 HEAD 전체 CI 후 main 병합됐다.

### 이어서 진행 중인 PR

- [#114 Shark 첫 Prestige 후 Shard1 저축 7200게임초](https://github.com/ball7847/incrementalheesoo/pull/114): 3600초 기존 원본 동결을 대조해 Shard1 저축은 첫 Prestige 이후 **+6387.1초에 둘째 Prestige 가능, +6387.2초 실제 UI 리셋**을 확인. 첫 p1 즉시 구매는 +2105.7초 가능/+2105.8초 리셋. **최신 HEAD 전체 CI 11/11 통과 후 main 병합**(`ffd820b`). [실제 원본 데이터](games/shark/second-prestige-7200s-summary.json).
- [#115 CE 899.91게임초 프로그램 비교](https://github.com/ball7847/incrementalheesoo/pull/115): 299.97초 동결 원본에서 909×30 ticks 연장, Increment/Mine 대 Increment/Memory/Mine 2정책. **최신 HEAD 전체 CI 11/11 성공 후 main 병합 완료**(`fc2f702`). [Money·Digits 동결](games/ce/original-program-900s-summary.json).

### 재개 시 안전 조건

1. PR 메타데이터의 **최신 head SHA**와 `/commits/{head}/check-runs`의 전체 성공 개수 확인. 과거 성공 로그만으로 후속 수정 커밋을 병합하지 않는다.
2. 코드/원본 SHA 차이: DD 원본 GitHub 22파일 중 배포 불일치2건, TPT 14파일 중 index.html 불일치1건, AD 원본 공개 빌드3개 SHA. 가상 게임초/실제 인간 시간, 새 원본 실행/파생 분석은 명시적으로 분리.
3. 재현 `python -m unittest discover -s tests -v`, `python growth-models/dd_native_seven_policy_frontier.py --check`, `python growth-models/verified_m3_catalog.py --check`. [6게임별 보유 증거/결손](reports/native-six-game-research-coverage-20261214.md) 참조.
4. 기존 정규화 DB 2551·수식47·레거시14구간/72정책/34쌍은 변경한 것이 아니다. **E4/M3 범위 제한2구간·전체 게임 인증0·엄격 자동 밸런스 적격0** 불변. 신규 M2 원본 브라우저 성공을 전체 게임이나 새 E4/M3로 승격하지 않는다.


## 2026-12-14 신규 병합 검증 인수인계 — 원본 브라우저 성장/정책

- 검증 후 main 병합: [#88 IMR 100초 Rank/Muscler](https://github.com/ball7847/incrementalheesoo/pull/88), [#89 DD 원본 600초](https://github.com/ball7847/incrementalheesoo/pull/89), [#90 AD 첫 차원 UI](https://github.com/ball7847/incrementalheesoo/pull/90), [#91 두 목적 정책 경계](https://github.com/ball7847/incrementalheesoo/pull/91), [#92 DD 1200초](https://github.com/ball7847/incrementalheesoo/pull/92), [#93 CE 프로그램 5정책](https://github.com/ball7847/incrementalheesoo/pull/93), [#94 목적 조건 검색](https://github.com/ball7847/incrementalheesoo/pull/94), [#95 4게임 16원본 정책 포트폴리오](https://github.com/ball7847/incrementalheesoo/pull/95), [#96 DD 1200초 유동성 기록](https://github.com/ball7847/incrementalheesoo/pull/96), [#98 DD 50개 60초 원본 시계열](https://github.com/ball7847/incrementalheesoo/pull/98), [#100 IMR/DD 목표시각 vs 보유량 경계](https://github.com/ball7847/incrementalheesoo/pull/100). **모두 해당 HEAD에서 전체 Actions 체크 성공 후 병합**.
- 재현 질의: `python growth-models/native_browser_policy_portfolio.py --check`, `python growth-models/native_policy_frontiers.py --check`, `python growth-models/dd_native_1200s_pacing_ledger.py --check`, `python -m unittest discover -s tests -v`.
- 저장소 6게임 정규화 2551·수식47, 레거시14구간·72정책·34비교쌍과 범위 제한 E4/M3 2구간은 **분리 집계**한다. 현재 엄격 자동 밸런싱 적격 0. DD GitHub 고정 원본과 공개 배포 2 SHA 차이, TPT index.html SHA 차이, 가상 게임초와 실제 벽시계 시간 차이를 보존한다.
- 다음 원본 우선순위: IMR 실제 Rank2·Muscler 초기화 경로, DD Gold 투자 중단 시점별 3600초 연속 성장, TPT 오프라인 생산 켜기/복귀, Shark 세 번째 Prestige, CE CPU/Base 최초 실제 UI 구매, AD 복수 Dimension 경제의 장기 원본 재생. **이들은 기존 병합 완료와 별개로 신규 검증 필요**.


## 2026-12-14 최신 후속 — IMR #88 및 DD #89 병합

- #88은 원본 Chromium Rank/Muscler 여섯 정책 DOM 클릭 실험으로 CI 성공 후 main `d32cc18` 병합.
- #89는 원본 DD Gold/Miner/Dragon 다섯 정책 실험으로 11개 CI 성공 후 main `4ba2937` 병합. 원본과 배포본 SHA 2개 차이는 미해결.
- 새 후속 [2목표 파레토 비교](reports/native-policy-two-objective-frontiers-20261214.md) · [JSON](growth-models/native-policy-frontiers.json) · [생성기](growth-models/native_policy_frontiers.py) · [테스트](tests/test_native_policy_frontiers.py). 재분석 전용, 인증 승격 금지.
- 다음 후보: DD Alchemy 정상 경로, IMR Rank2/저장, Shark 세 번째 Prestige, TPT 오프라인 설정 on 실측.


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

## 2026-12-11 23시대 재개 — M3 최초 구간 심사 및 Shark 첫 Prestige 원본 장시간 실행

- **최신 병합 확인**: [Shark 정책 PR #70](https://github.com/ball7847/incrementalheesoo/pull/70) `1af66af8c24ac7c7348cac26c168286816362ecf`; [CE 강화31 PR #71](https://github.com/ball7847/incrementalheesoo/pull/71) `df530ebadc85756ca6dc915ddc72a1f8c951cceb`; [DD Alchemy·Platinum PR #69](https://github.com/ball7847/incrementalheesoo/pull/69) `a4166eed365552c70627eae28b9ae3deadde8d9a`; [DD Platinum 지급20상태 PR #72](https://github.com/ball7847/incrementalheesoo/pull/72) `1e065d9a874536ade46aec19eea70cb075f94aa1`; [Shark 브라우저 3정책 대조 PR #73](https://github.com/ball7847/incrementalheesoo/pull/73) `56400f03b4f618afb6ba4270bb9d7e91d6fc8710`. 전부 최신 해당 PR HEAD CI 8개 성공 후 병합. 이전 병합 #67/68도 유지.
- **Shark 원본 Chromium 3정책**: s1을 120초까지만 구매하는 경우 첫 s2=188.2초, 240초까지만 구매하면 284.2초, 무한 s1 투자 정책은 320초 s2 미도달. 원본 VM 33 체크포인트 매치·정밀도 1e-8 이내. 새 초기 상태·10Hz 자동 입력 예산·가상 게임시간; 실제 인간의 조작시간이 아님.
- [PR #74](https://github.com/ball7847/incrementalheesoo/pull/74) **미병합**: 원본 브라우저 실험이 **Shark 처음 시작→첫 s2 구매 단일 구간**의 E4/M3 필요조건을 충족하는지 `growth-models/certify_shark_first_s2.cjs`로 엄격 검증; 새로운 라이브 Chromium 결과 필수, 56 해시·33 체크포인트·10Hz/30Hz·기준선 null·1e-8 오차, 1차 [CI #48796288255](https://github.com/ball7847/incrementalheesoo/actions/runs/48796288255) 성공. 고정 `growth-models/shark-first-s2-m3-evidence.json`과 --check 추후 CI 전체 성공/병합 확인 **전에는 M3 공식1이라고 집계 금지**. 사용자 게임 자동밸런스 적격0, 인간 벽시계/저장/오프라인 미검증.
- [PR #75](https://github.com/ball7847/incrementalheesoo/pull/75) **미병합**: Shark 원본 공식 HTML에서 fresh start→첫 Prestige 요구(`totalFish>=1e36`)를 10Hz 최대 3600 게임초 2개 정책으로 추적. `games/shark/first-prestige-browser.cjs`와 전용 CI. 첫 Prestige 미도달 시 null/censored, 임의 시간 추정 금지. 장시간 원본 CI가 아직 실행 중이라 결과·M3 인증 없는 상태.
- **다음 필수 순서**: #74 엄격 인증 재실행 및 전체 CI 확인 → 성공 시 main 병합·범위 한정 M3 최초 인증 집계 업데이트; #75 새 원본 경로 CI 결과 확인→자료 동결·회귀 게이트→보고서→전체 CI 통과 시 병합; 첫 Prestige 실제 도달 시 리셋/후속 주기 확장, 미도달 시 정책/시간상한을 명시해 보완. 기존 6게임/14구간/72정책/34쌍 등록 수치는 미등록 실험 중복 합산 금지.

## 2026-12-11 최신 상태: Shark 첫 s2 정책·브라우저 검증 main 병합, 후속 PR

- **main 병합 완료**: [Shark PR #67](https://github.com/ball7847/incrementalheesoo/pull/67) 공식 Chromium 10/30Hz 초기320초 독립 교차검증; [CE PR #68](https://github.com/ball7847/incrementalheesoo/pull/68) Quantum 후 60초 원본 Qubit 획득; [Shark PR #70](https://github.com/ball7847/incrementalheesoo/pull/70) 동일 초기 상태 s1 투자와 미투자 비교, squash SHA `1af66af8c24ac7c7348cac26c168286816362ecf`. PR #70 모든 CI 8/8 통과 후 병합.
- **Shark #70 정량**: 320초 투자 정책 첫 s2 188.2초, s1 안 사면 같은 시간 내 s2 미도달(null). Fish 잔액 993166152.3964871 vs 16692.199999999695 (59,498.82배), Fish/s 10983113.999999968 vs 159.99999999999991 (68,644.46배). 이는 가상 10Hz 행동 예산의 원본 Chromium 결과이며 모든 플레이/최적 정책을 나타내지 않음.
- [PR #69](https://github.com/ball7847/incrementalheesoo/pull/69): DD 원본 Alchemy/Platinum 43개 경계 + 5개 MaxAll 게이트 비교, 전용 CI 성공/동결, 대형 4게임 매트릭스 전체 통과를 확인한 후 병합. 오래된 충돌 PR #45는 #69 이관 후 병합 없이 종료.
- [PR #71](https://github.com/ball7847/incrementalheesoo/pull/71): CE Upgrade31 원본 직접 구매 vs 보류 6개 60초 정책, 10Hz에서 Qubit 누적/가용 저축5/5, 2개 즉시구매9/7, 5개 지연구매8/6. 최초 전용 CI 성공, 정확한 스냅샷 및 현재 전체 CI 확인 후 병합.
- [PR #72](https://github.com/ball7847/incrementalheesoo/pull/72): DD 업데이트 원본 Platinum 산출 수식 + 실제 전환 20조건. Gold2천만/Fire6레벨0~3 때 24/72/128/202 Platinum 지급, Gold0, 쿨다운3. 전용 CI 최초 성공, 엄격 회귀 전용/공통 CI 확인 후 병합.
- [PR #73](https://github.com/ball7847/incrementalheesoo/pull/73): Shark 추가 공식 Chromium VM 정책 교차검증, `s1-forever`는 320초 s2 미도달, `s1-stop240-s2once`는 284.2초 첫s2; 기존 VM과 33 체크포인트 1e-8 이내 상태 일치. [CI 원본 브라우저 실행](https://github.com/ball7847/incrementalheesoo/actions/runs/48794915998) 성공, 공통 전체 CI 확인 후 병합.
- **다음 우선**: 열린 PR #69/#71/#72/#73 각 최신 SHA의 워크플로 완료 여부 확인, 실패 시 수정/성공 시 main 병합; 1개 첫s2 M3 가능성 체크리스트 심사(성장 구간 한정, 타임스케일/동작범위/미검증 분기 기록), 이어 첫 Prestige 정상 독립 구간. 기존 6게임·14구간·72정책·34정책 비교 수는 별도 미등록 실험을 합산하지 않고 보존, 자동 밸런스 적격0 유지.

## 2026-12-11 추가 원본 투자/변환 실험 (PR #71·#72, 미병합)

- [CE PR #71](https://github.com/ball7847/incrementalheesoo/pull/71): `games/ce/quantum-upgrade31-policy-probe.cjs`/고정 `quantum-upgrade31-policy-summary.json`/보고서 `reports/ce-quantum-upgrade31-policy-20261211.md`. 원본 Quantum 지급 Lab1→10/30Hz 60초; Quantum Upgrade31(가격 Qubit2, 실제 ×100 Qubit/s)을 총 Qubit2/5에서 각각 구매 또는 미구매. 전용 최초 CI #48793361144 성공. 10Hz 60초 누적/가용 Qubit은 저축5/5, 조기구매9/7, 늦은 구매8/6. 구매 전 조건 Money/RP는 주입, M2 유지. 동결 --check 최신 CI와 공통 테스트 통과 확인 후 병합.
- [DD PR #72](https://github.com/ball7847/incrementalheesoo/pull/72): `games/dd/platinum-yield-conversion-probe.cjs`/동결 `platinum-yield-conversion-samples.json`/보고서 `reports/dd-platinum-yield-conversion-20261211.md`. 고정 원본 updateSmall의 Platinum 계산 구문만 그대로 추출·실행, Gold5값×Fire6 0~3=20개 주입 조건에서 원본 `platinumConvert()` 연동. 전용 최초 CI #48793917327 성공. Gold 2천만 조건에서 Platinum 24/72/128/202; 변환 후 Gold0/쿨다운3. 후반 보정은 비활성, 전체 updateSmall·정상 성장 경로 아님(M1). 동결 --check 최신 CI 이후 병합.
- **공통 주의**: PR #69 DD 경계·PR #70 Shark 첫s2 정책 비교도 정상 원본 CI 성공, 4게임 대형 행렬 CI는 GitHub 러너 대기로 늦어져 아직 병합하지 않았다. 완결 CI 상태를 다시 조회하고 정상 전체 성공 후 #69→#70→#71→#72 순으로 병합하거나 독립 파일 충돌 여부를 확인한다. 구간/자동 밸런스 적격 및 6게임·14구간·72정책 등록 수치를 검증 없이 바꾸지 말 것.

## 2026-12-11 22시대 최신 재개 지점 — 독립 브라우저 + 시간축 성장 실험

- **main 병합 확인**: [Shark 공식 HTML Chromium 원본 대조 PR #67](https://github.com/ball7847/incrementalheesoo/pull/67), squash `3bf8470a379f3b360b9732e5b825dd46e05dbd6b`; [CE Quantum 이후 60초 원본 calcAll PR #68](https://github.com/ball7847/incrementalheesoo/pull/68), squash `8b0bcd76d5d9d9b96e88198b0ba2ee32158152d9`. 각 PR의 전체 8개 CI 워크플로 성공 후 병합.
- **Shark 독립 Chromium 근거**: [브라우저 결과](reports/shark-browser-reference-plan-20261211.md) · [CI](https://github.com/ball7847/incrementalheesoo/actions/runs/48789909681). 초기 320초 10Hz 원본 게임 HTML+DOM 구매 vs 기존 VM 33 체크포인트 상태 불일치0, Fish 최대 상대오차 4.350209e-14, 첫 s2=188.2초. 30Hz 원본 루프도 같은 첫 s2; 시계는 가상 정수 ms, 인간 벽시계가 아님.
- **CE 시간축 검증**: [보고서](reports/ce-quantum-accrual-20261211.md) · [고정 이벤트](games/ce/quantum-accrual-summary.json). 원본 quantum/quantumReset 후 6개 10/30Hz 정책×60초, Qubit 0/5/12, 30Hz Lab3 첫 틱 0.033초에서 5 Qubit. 초기 Money/RP는 주입되었으므로 정상 게임 첫 Quantum 도달 시각 아님.
- **진행 중 PR #69 (DD)**: [원본 Alchemy/Platinum 43개 상태와 Platinum7 직접/최대구매 5개 차이](https://github.com/ball7847/incrementalheesoo/pull/69), [관측 보고서](https://github.com/ball7847/incrementalheesoo/blob/mine/dd-alchemy-platinum-rebased/reports/dd-alchemy-platinum-native-boundaries-20261211.md). 전용 CI 실제 실행 성공·스냅샷 고정, 공통 전체 CI 완료 후 병합 판단. 과거 충돌 PR #45와 중복이므로 #69 병합 시 #45 정리.
- **진행 중 PR #70 (Shark)**: [동일 초기 상태 s1 투자 vs 무투자 공식 Chromium 320초 비교](https://github.com/ball7847/incrementalheesoo/pull/70). 첫 원본 CI 성공: 투자 s2 첫 도달188.2초, no-s1는 320초 내 미도달(null); 최종 Fish 993166152.3964871 vs 16692.199999999695 (약59498.82배). [동결 요약](https://github.com/ball7847/incrementalheesoo/blob/mine/shark-first-s2-browser-baseline/games/shark/browser-s2-policy-summary.json). 원본 재실행 실패 게이트 신규 도입; 최신 CI 및 본 PR 병합은 아직 확인 필요.
- **마이닝 수량**: 정규화2551/수식47/기존 레지스트리 6게임·14구간·72정책·34정책쌍 유지. 새 실험은 별도 저장하여 중복 합산 금지. **M3 인증 0, 엄격 자동밸런스 적격0** 보존. 첫 s2 독립 브라우저 경로는 E4/M3 심사 후보이나 저장·오프라인·실시간 사용자 플레이와 모든 정책을 검증하지 않았다.
- **실제 다음 행동**: #69/#70의 최신 CI 모든 잡 확인→실패 원인 수정/성공 시 main 병합→README/PROGRESS/HANDOVER 최신화→Shark 초기 첫 s2 구간의 M3 적격 기준을 체크리스트로 심사→CE 정상 Reboot/RP→Quantum/ DD Gold→Alchemy→Platinum의 정상 시간축으로 확장. **원본 파일을 연구 저장소에 커밋하지 말 것.**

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


## 2026-12-11 Shark 첫 Prestige 제한 모델 및 원본 검증 준비
- [축소 모델 보고서](reports/shark-prestige-projection-20261211.md), `node games/shark/prestige-projection.cjs --check`.
- 기존 10Hz/30Hz 원본 체크포인트 92개 대조, 상태 불일치 0, 최대 Fish 상대차 2.86e-13. 320초 원본 일부 필드에서 출발한 29정책×3시계의 87개 연장 모델; 원본 장기 실측과 구분. 10Hz 상한300 Lv15 436.5초/s3 489.6초, 상한600 Prestige 조건 3052.2초.
- `node games/shark/prestige-native-sparse-probe.cjs`는 원본 초기 상태부터 희소 이벤트 calc/구매/reset/p1 경로를 확인하기 위한 검증이며, CI 결과 확인 전 원본 성공 주장 금지. 기존 원본 14구간·72정책·34쌍 및 M3=0/자동밸런스 금지 유지. 다음은 원본 실행 로그 대조 및 고정, 최초 환생 뒤 회복과 두 번째 Prestige.


## 2026-12-11 Shark 최초 Lv.7→s2 원본 320초 도달 (PR #50)

- [320초 3정책 실험](reports/shark-first-s2-reserve-320s-20261211.md) · [원본 99체크포인트](games/shark/first-s2-reserve-320s-10hz-samples.json) · `node games/shark/first-s2-reserve-320s-10hz-probe.cjs --check`.
- 10Hz 기준 원본 행동 정책: s1 계속 구매 → Lv.7/s2 미도달. **s1을 120초부터 중단** → Lv.7 170.2초, s2 188.2초. **240초부터 중단** → Lv.7 270.7초, s2 284.2초. 동일 조건에서 첫 s2 구매 96초 차이.
- 240초 공유 구간을 [이전 원본 VM 결과](games/shark/first-s2-240s-10hz-samples.json)와 전체 객체 일치로 대조. 단 기존 30FPS·120초 기준선과 10Hz·120초는 Fish 잔액 +54.84% 차이, 정상 브라우저 참조/M3 인증 아님.
- 성장 포트폴리오 **14개 구간·72개 정책(52 도달/20 미도달), 34쌍 비교(22 도달 쌍/12 결측 쌍)**. 새 성장 구간 Shark 최초 s2, 목표시간 정책 선택기에 `--segment shark-first-s2-reserve-320s --goal first_s2=200` 연결.
- **다음 소스 마이닝 우선:** 같은 고정 원본 기준 Lv.9 → Lv.15/s3 비용1e21로 확대하면서 10Hz와 30FPS 간 원본 상태 차이/액션 예산을 분리 대조. 첫 Prestige 1e36 도달 시간과 환생 회복은 아직 미측정.


## 2026-12-11 목표 시간 기반 정책 선택 도구 (PR #48 예정)

- [실용 1차 의사결정 도구](growth-models/goal_policy_selector.py), [사용/한계 보고서](reports/goal-policy-selector-20261211.md), [회귀 테스트](tests/test_goal_policy_selector.py).
- CE CPU/Base, DD Gold 2천만/10억, Shark Lv.4/Lv.5/Prestige 관측 목표를 허용한 M2 원본 부분 증거 선택기로서, 목표 마감시간·초기 조건 코호트·명시적 스크립트 행동 예산을 입력받는다.
- DD Fire1 서로 다른 주입 시작 상태 교차 비교 금지, null 목표는 비교 제외, 인간 입력 횟수 대신 스크립트 실행 횟수 사용 여부를 명시. 새 게임 경제 계수 생성 기능이 아님.
- `python -m unittest discover -s tests -v` 및 `.github/workflows/python-validation.yml`에 CE/DD/Shark CLI 재현 검증을 연결. 첫 M3는 여전히 0; 이후 게임 하나의 정상 플레이 독립 참조 및 사용자 게임 `balance fit` 실제 목표 검증을 우선한다.


## 2026-12-11 Shark 120초 원본 성장 이어붙이기 (PR #47)

- [120초 4정책 보고서](reports/shark-prestige-continuation-120s-20261211.md), [원본 스냅샷](games/shark/prestige-continuation-120s-samples.json), `node games/shark/prestige-continuation-120s-probe.cjs --check`.
- 원본 42초와 일치 검증 후 Shark Lv.5는 s1 반복 정책 두 개에서만 93.4666667초 관측. 레벨만/1회 s1 정책은 120초 미도달. Prestige 누적 Fish 1e36 조건은 **네 정책 모두 미도달**(모든 리셋 0회).
- 240초 최초 시도는 Node VM 실행 제한 210,000ms 초과로 **실패**. 120초 실행은 기존 원본 CI에서 성공했고 스냅샷을 고정한 뒤 --check 강제. 장기 원본 VM 비용이 크므로 다음은 중간 상태를 **원본에서 검증한 단위로 연결**하고 정책·첫 Prestige 해금까지 선행 연구/업그레이드를 포함하라.
- 현재 포트폴리오 13구간·69정책(50 도달,19 미도달)·동일 이벤트 31쌍(21 양쪽 도달,10 한쪽 이상 미도달). 신규 M3/E4/자동 밸런스 승격 없음.


## 2026-12-11 다중 목표 정책 경계 추가

- [CE/DD 2목표 Pareto 보고서](reports/multi-goal-policy-frontiers-20261211.md), [고정 결과](growth-models/multi-goal-frontiers.json), `python growth-models/multi_goal_frontiers.py --check`를 사용한다.
- **CE 첫 CPU·Base**는 목표에 따라 선호 구매 순서가 달라 두 정책이 모두 관측 경계에 남는다. **DD Fire1 보유/미보유**는 서로 다른 주입 출발 상태이므로 정책을 교차 순위화하지 않는다.
- 총 3개 출발 상태 집단·19정책 중 9개만 두 목표 모두 관측, 10개는 하나 이상 미도달; 지배 2·비지배 7(동률 포함). 기존 12구간·65정책·29쌍과 중복 분석이며 합산 금지.
- 이번 산출물은 **기존 M2 결과의 2차 비교**일 뿐 새 원본 실행/E4/M3/자동 밸런스 승격은 없다. 다음은 실제 원본 CE Quantum 또는 DD Stage3 전이/참조 비교.


## 2026-12-11 이후 최우선 재개 규칙: 성장 모델 중심 마이닝

**기존 목록의 오래된 시간순 지시보다 이 절을 우선한다.** 원본 고정과 데이터 검증을 유지하면서, 신규 코드 수집이나 동일 콜백 반복 확대보다는 **원본 검증 → 연속 성장 구간 → 도달 시간/리셋 주기/투자 회수 → 비교 가능한 설계 증거**를 우선한다.

- [전환 운영 가이드](docs/growth-model-first-mining.md) · [분석 단위 템플릿](growth-models/SEGMENT-TEMPLATE.md) · [공통 지표 정의](comparisons/metric-contracts.md) · [성장 모델 작업 영역](growth-models/README.md).
- 새 작업은 먼저 하나의 **게임·버전·목표 이벤트·초기 상태·정책**을 정한다. 해당 이벤트까지의 원본 전이·자동화·생산·리셋 의존성만 우선 수집하고, 분기별 중간 상태를 실제 원본과 대조한다.
- 직전 TPT 전체 `doReset` 28개 메서드의 2,606회 격리 함수 호출은 원본 실행 증거(E2)이며 **rowReset 전체/정상 해금 경로/연속 성장/전수 완료가 아니다**. DD의 30분·4시간 부분 성장 모형은 **M2 수준의 제한적 가상 정책**이며 실제 플레이 평균과 최적 경로가 아니다.
- 추천 다음 성장 구간: **TPT** 실제 rowReset과 첫 프레스티지 전후 회복; **DD** Stage2 이후 Gold/Fire 및 Fire 강화2·4·5; **CE** 초기→Quantum; **Shark** 첫 Prestige→Core; **IMR** 첫 Mass 리셋/스케일링; **AD** 저티어→Galaxy/Infinity. 덜 검증된 4개 게임을 의도적으로 포함한다.
- M3 도달을 주장하려면 원본의 실제 진행 가능 경로, 이벤트 시간, 원본 참조 실행과의 체크포인트 대조가 필요하다. `numeric_simulation_ready` 등 기존 게이트를 통과하지 못한 레코드를 자동 밸런싱 입력으로 사용하지 않는다.
- 세분화된 작업 기록은 [전환 이후 TASKS](TASKS.md) 첫 절, 결과는 [PROGRESS](PROGRESS.md)의 신규 성숙도 보고 절에 분리 기록한다. 기존 과거 작업 이력은 삭제하지 않는다.

---


작업 루트는 `/workspace/incremental-mining`이다. 자율 수행 지시에 따라 다음 미완료 작업에 바로 착수한다. [PROGRESS.md](PROGRESS.md)와 [TASKS.md](TASKS.md)를 보고 최근 커밋과 변경 여부부터 확인한다.

1. `git log --oneline -8`, `git status --short`, `python database/query.py audit`로 버전과 현황을 확인한다.
2. `python tools/fetch_evidence.py all --directory ../work`는 배포 해시 캐시를 복구한다. AD 원본의 추가 소스는 [AD 재현 절차](games/ad/README.md)를 따른다.
3. `python -m unittest discover -s tests -v`와 게임별 README의 체크를 실행한다. 고정 SHA가 불일치하면 먼저 이전 기준을 찾는다.
4. CE 8개 연구의 두 통화 비용·레벨·선행을 보강하고 후속 Quantum·Singularity 배율 순서를 정리한다. `games/ce/extract.cjs`가 생성 원본이다. 원본 실행에서만 관측된 결함은 이슈와 위치를 남기고 원본을 수정하지 않는다.
5. TPT의 layer 콜백을 목록화하고 DD 중앙 스크립트의 상태 이전 표를 확장한다. Shark·IMR 및 AD의 후속 단위는 각 게임 README와 [TASKS.md](TASKS.md)에 있다.
6. 분석 후보의 핵심 수치, 코드 조건, 정수화, 배율 순서를 정규화하고 독립 테스트를 추가한다. 원본 코드와 에셋은 외부 캐시에 둔다. 파생 DB는 다시 생성한다.
7. 단계별 결과·범위·실패·다음 시작점을 업데이트하고 변경 사항을 커밋한다.

## 2026-12-10 작업 재개 추가

- `python games/dd/normalize_costs.py`, `python games/dd/normalize_achievements.py`로 DD 정적 비용·업적 요구 상수를 재생성한다.
- `python tools/inventory_lineage.py --json`으로 여섯 게임 후보와 정규화 ID 연결 현황을 감사한다. 각 후보의 실제 UI/효과 여부와는 별개다.
- `python database/query.py records --game dd --kind achievement` 및 `--kind upgrade`로 새 레코드를 조회한다.
- 다음 마이닝은 DD의 동적 효과·해금 조건을 정적 상수와 연결하고, IMR·Shark·TPT·AD 원본 코드의 동적 분기를 순차 대조한다.
- `games/dd/*-records.json`의 `data.*_verified: false`를 변경하려면 관련 원본 함수 실행 검증과 근거를 먼저 추가한다.

## 2026-12-10 최신 재개 상태: 2,430개 정규화 레코드

```sh
python tools/normalize_source_candidates.py tpt --check
python tools/normalize_source_candidates.py dd --check
python games/imr/normalize_costs.py
python tools/design_readiness_audit.py --json
python tools/inventory_lineage.py --json
python database/query.py audit
python -m unittest discover -s tests -v
```

- TPT: 기존 12개 대표 레코드 + 531개 출처 고정 정적 선언. **동적 콜백 함수 본문/실행 결과**를 후속 마이닝에서 연결한다.
- DD: 기존 466개 + 초기값 235·고유 계층명 9개. 저장 복구 및 프레스티지 리셋 경로를 통해 **초기값의 실제 유지/초기화**를 대조한다.
- IMR: 기존 7개 대표 수식 + 955개 런타임 Decimal 비용. 그중 **368개 비유한 엔진 출력**을 구매 가능 금액으로 오해하지 않는다. `numeric_simulation_ready: false`를 유지한다.
- 마이닝된 전체 2,430개 레코드 중 *자동 밸런싱 적용 가능* 여부는 `tools/design_readiness_audit.py`의 명시적 세 가지 검증 플래그 기준으로 판단하며 현재 0개다. 이는 전체 레코드의 가치 또는 원본 공식 표본검증의 부재를 의미하지 않는다.
- 향후에는 동적 비용/효과/해금/초기화의 실제 실행 샘플을 늘리고 해당 테스트를 원본 코드 SHA와 연결하라. 검증 성공을 근거 없이 100% 콘텐츠 완료로 표시하지 않는다.


## 2026-12-10 원본 실행 CI 재개 지침

- 최신 GitHub `main`을 동기화하고 [원본 회귀 보고서](reports/runtime-regression-20261210.md)를 읽는다.
- GitHub Actions `ce-runtime.yml`, `four-game-runtime.yml`, `ad-pinned-runtime.yml`, `python-validation.yml`의 통과 상태를 확인한다.
- DD 광부 구매 1,503상태 회귀는 `games/dd/miner-bulk-sweep.cjs` 및 고정 결과 `games/dd/miner-bulk-sweep-summary.json`에 있다. 구매 정책과 반올림 연산을 섞지 말고 시뮬레이션을 검증한다.
- IMR `games/imr/analyze.cjs --verify-source`는 등록 1,469개, 공식 7개, 비용 955개를 원본 기준으로 비교한다. 4개의 특수 가수 변동과 368개 비유한 값은 아직 원인을 규명하지 않았으며 자동 밸런스 모델에 사용하지 않는다.
- Shark `games/shark/analyze.cjs --verify-source`는 대표 공식·등록객체를 검증하며 원래 3×720틱 모델의 느린 전체 재생은 별도 실행한다.
- AD의 `ad-pinned-runtime.yml`은 커밋 고정 원본의 산출물과 수치 원형 테스트를 실행한다. 게임 전체 후반·엔드게임을 검증한 것이 아니다.
- 다음 마이닝 작업은 기본 공식의 실행 결과를 게임 상태·업그레이드·해금·리셋과 직접 연결하여 재현 가능 영역을 넓히는 것. 반올림 불일치와 원본 버전 차이를 설계 오류로 섣불리 수정하지 않는다.


## Shark 비용 함수 마이닝 추가

- [분석 보고서](reports/shark-cost-probe-20261210.md) 및 `games/shark/upgrade-cost-samples.json`을 확인한다.
- `python games/shark/normalize_costs.py`로 23개 정규화 비용 레코드를 재생성하고 `node games/shark/upgrade-cost-probe.cjs --check`로 실제 고정 원본의 69개 가격 표본을 비교한다.
- 가격 함수의 출력값과 실제 구매·할인·해금 정책은 아직 별개다. 자동 시뮬레이터에 무조건 연결하지 않는다.
- 다음 목표: `SHARK_UPGRADES`의 모든 구매 경로 및 할인·스케일링·리셋 처리를 원본에서 검증하고, 23개 외 업그레이드/자동화 비용으로 확장한다.


## Shark 후속 비용 함수 94개 인수인계

- `games/shark/extended-cost-probe.cjs --check`는 원본 배포 코드에서 94개 비용 함수를 레벨 0·1·2로 호출해 282개 값을 검증한다. 기존 `upgrade-cost-probe.cjs --check` 69개와 함께 실행한다.
- `games/shark/cost-records.json`은 117개(기존 23 + 신규 94)로 확장됐다. `python games/shark/normalize_costs.py`로 전체 재생성이 가능하다.
- 자동화·리미트·업그레이드별 실제 구매 경로와 조건은 미검증이다. 각 레코드의 `numeric_simulation_ready: false`를 유지한다.
- [확장 결과](reports/shark-extended-cost-probe-20261210.md). 다음에는 자동화의 요구 통화, 해금 조건, 프레스티지 리셋을 실제 코드 경로에서 대조한다.


## Shark s1 구매/일괄 구매 원본 대조

- [s1 실행 8상태](reports/shark-purchase-paths-20261210.md)의 재현 명령은 `node games/shark/purchase-s1-probe.cjs --check`다. 신규 코드와 기본 세이브를 혼동하지 않는다.
- `games/shark/purchase-records.json` 2개가 SQLite에 등록되며 `tools/design_readiness_audit.py`가 별도 기록한다.
- 수식/정밀도보다 더 중요할 수 있는 원본 **구매 명령 단위 소비 규칙** 차이를 발견했다. 다음 단계에 다른 Shark 업그레이드와 자동화의 할인·해금·일괄 구매, 이어서 프레스티지 리셋을 실제 런타임에서 대조한다.


## Shark 여러 통화 구매 추가 검증

- [원본 s2/p1 구매 실험](reports/shark-multi-currency-purchase-20261210.md) 및 `node games/shark/purchase-s2-p1-probe.cjs --check`로 최초 상태 8개를 검증한다.
- Shark `purchase-records.json`에는 s1 2개, s2·p1 각 1개로 총 4개 범위 제한 상호작용이 있다. 비용/해금/잔액 대조 범위를 넘어선 의미는 추정하지 않는다.
- 후속: Prestige 획득 후 실제 초기화·유지 조건과 p1 비용 증가율 및 bulk 구매를 정책별로 검증.

## Shark 리셋·구매 정책 정적 감사 후속

- [리셋 8종·구매 공식 7종 원본 감사](reports/shark-reset-matrix-20261210.md)를 읽고 `node games/shark/reset-purchase-regression.cjs`의 CI 결과를 먼저 확인한다.
- 정적 코드 감사와 신규 실행 테스트의 통과 여부를 분리한다. 이후 core의 c1/c2 보존 및 humanoid/black-hole 연쇄 리셋을 조건별 원본 실행으로 확대한다.

## Shark 조건부 리셋·자동화 후속 (2026-12-10)

- [조건부 원본 검증](reports/shark-conditional-reset-automation-20261210.md)와 `games/shark/conditional-reset-regression.cjs` (26상태), `games/shark/automation-purchase-regression.cjs` (10상태)을 기준으로 재개한다.
- Humanoid 진화 목표 3의 탐험 깊이 복원 후 Core가 일부를 재초기화하는 **최종 상태 우선** 순서 문제를 반드시 유지한다.
- 후속은 Core/Humanoid/BH/Prestige 합산 보상 및 연구별 리셋 행렬, 자동화 구매 가능한 구간과 실행 주기, 장기 재현 순으로 진행한다. 실제 누적 성장 체크포인트와 독립 주입 시나리오를 혼동하지 않는다.

- `node games/shark/automation-interval-probe.cjs --check`로 원본 등록 AUTOMATION 23개의 첫 가격·최대 레벨·tick 하한을 검증한다. [고정 표본](games/shark/automation-interval-samples.json)을 변경할 때 원본 버전·반올림을 함께 기록한다.

## Shark Prestige/Core 지급 구간 표본

- [원본 보상 곡선](reports/shark-prestige-core-gain-20261210.md): `node games/shark/prestige-core-gain-probe.cjs --check`로 고정 원본 58개 지급 및 해금 상태 대조.
- Prestige 48개(누적 Fish 지수 16 × 기본/p4/Shark Lv.20), Core 10개(누적 Shard 지수). 원본 함수 결과는 [스냅샷](games/shark/prestige-core-gain-samples.json)으로 유지한다.
- 주입 상태의 보상 곡선과 실제 진행 시각·해금 도달 가능성은 구분한다. 다음은 비용/생산 상태까지 연결한 시간 궤적 비교다.

## DD 광부 구매 확장 실험

- [Gold 0~2,000 / Platinum index3 0·1·2, 6,003상태](reports/dd-miner-bulk-expanded-20261210.md) 실험. `node --expose-internals games/dd/miner-bulk-sweep.cjs` 및 `node --expose-internals games/dd/miner-bulk-extended.cjs --check`를 실행한다.
- 추가 4,500상태에서 개별/일괄 광부 수 차이 358개가 모두 일괄 구매 -1개였으며 조건별 불일치 105/108/145. 전체 범위 기존+신규 불일치 503/6003. 시간 전략 결과는 별도로 검사한다.

## DD 원본 Miner 시간축 구매 정책 (2026-12-10)

- [300초·9정책 비교](reports/dd-native-time-policy-20261210.md), [고정 궤적](games/dd/native-time-policy-samples.json), 재실행 `node --expose-internals games/dd/native-time-policy-probe.cjs --check`.
- Fire=0, Gold 0, 광부 0, 클릭 1회/초, 생산 0.5초 적립, 매 틱 구매 1회. 원본 `buyMiner` 및 `buyMaxMiners`를 사용하되 UI 갱신 타이밍은 모델의 가정이다.
- 300초 single/bulk의 광부 수는 index3=0/1/2에서 각각 36/38/40으로 같고, 잔여 Gold와 5·10개 도달 시각은 다르다. 다음은 브라우저 갱신/실제 해금/Fire를 결합하는 단계다.

## DD 배포 코드의 150ms/500ms 스케줄 후속

- [배포 갱신 주기와 9개 정책 비교](reports/dd-update-cadence-equivalence-20261210.md) · [관측값](games/dd/large-tick-policy-samples.json) · `node --expose-internals games/dd/large-tick-policy-probe.cjs --check`.
- 배포 `script.js`의 `updateSmall 150ms` / `updateLarge 500ms` 및 실제 Gold 적립 문장을 고정했다. 이번 300초, 9개 시나리오에서 즉시 생산 500ms 모델과 일치. 전체 브라우저 시간루프를 구현했다는 뜻은 아니다.

## Prestige Tree 2,116개 콜백 의존성 감사 (2026-12-10)

- [원본 AST 감사](reports/tpt-callback-dependency-audit-20261210.md) · [2,116개 콜백 원시 위치·헬퍼 참조](games/tpt/callback-dependency-samples.json) · `node --expose-internals games/tpt/callback-dependency-probe.cjs --check`.
- 원본 addLayer 등록 31개에서 최상위/업그레이드/마일스톤/구매 가능/챌린지/클릭 가능/업적 등의 콜백 2,116개와 조건·효과·리셋 헬퍼 참조 1,165건을 정적으로 확보했다. 531개 콘텐츠 후보와 중복 개념이므로 합산하지 않는다.
- 다음 실행 테스트는 `layerShown`, `doReset`, `onPrestige`, `effect`, `canAfford` 등 각 콜백을 고정 상태에서 실제 호출하고 조건/보존/수치 결과를 별도 분리 검증한다.

## TPT layerShown 원본 실행 105개 상태

- [원본 15종 표시 함수×7개 주입 상태](reports/tpt-layer-shown-runtime-20261210.md), [스냅샷](games/tpt/layer-shown-runtime-samples.json), `node --expose-internals games/tpt/layer-shown-runtime-probe.cjs --check`.
- `layerShown`은 UI 표시 조건만 검증한다. `canReset`·`onPrestige`·`doReset`과 실제 해금 경로는 검증되지 않았다. p만 해금하면 b/g가 표시되고, q와 ss만 주입하면 ba가 표시되지만 실제 진행에서 해당 주입 상태의 도달 가능성은 별개다.

## TPT 계층 전체 31개 표시 판정 (2026-12-10)

- [원본 layerShown 전체 31×17=527건](reports/tpt-all-layer-visibility-20261210.md) · [고정 JSON](games/tpt/all-layer-shown-samples.json) · `node --expose-internals games/tpt/all-layer-shown-probe.cjs --check`.
- 최초 31계층에서 p와 a가 표시됨. 업적 a21+player.scShown 모두 필요할 때 sc 표시, t 또는 s 하나면 ab 표시. 초기 15계층 실험과 중복 상태는 교차 회귀한다. 다음 단계는 `doReset`과 `canReset`의 실제 조건·보존 규칙 대조.

## TPT p/t/e/s/m doReset 보존 행렬 (2026-12-10)

- [원본 함수 5종×리셋 주체 13개×상태16개=1,040건](reports/tpt-reset-retention-matrix-20261210.md), [정규 관측 JSON](games/tpt/five-layer-reset-samples.json), `node --expose-internals games/tpt/five-layer-reset-probe.cjs --check`.
- 직접 `layerDataReset` 호출 560건, 보존 항목이 존재한 호출 187건. s의 q2 보너스는 재설정 주체 q/h에서만 buyables와 spent까지 보존함. 이후 layerDataReset 내부 저장 변형과 다른 23개 doReset 콜백을 확인한다.

## TPT Space 실제 원본 저장 필드 연쇄 리셋

- [Space doReset + layerDataReset + resetBuyables + layOver 통합 실행 8개 상태](reports/tpt-space-integrated-reset-20261210.md) · [고정 JSON](games/tpt/space-real-reset-samples.json) · `node --expose-internals games/tpt/space-real-reset-probe.cjs --check`.
- q2에서 q/h 리셋은 `spent=15`, `buyables[11]=3`을 보존하지만 `spentOnBuyables=0`으로 초기화한다. ma 리셋은 q2여도 spent/buyables가 초기화된다. getStartBuyables/getStartChallenges/getStartClickables 및 mod.js의 alwaysKeepTheseVariables는 고정 원본에서 실행·추출한다. 레이어 구매 등록은 index11의 축소 모형이며 다른 필드와 전체 rowReset은 후속 검증 대상.

## DD Fire 강화 원본 구매 96개 상태 (2026-12-10)

- [Fire 강화 1~6 × 잔액 16종](reports/dd-fire-native-purchase-20261210.md) · [고정 결과 JSON](games/dd/fire-native-buy-samples.json) · `node --expose-internals games/dd/fire-native-buy-probe.cjs --check`.
- Fire 강화4에서 보유 Fire=500(첫 비용)일 때 개별 구매는 1레벨, `fireBuyMax`는 0레벨이 되는 원본 실행 경계 확인. 같은 레벨에서도 잔액이 달라진다. 후속은 원본 역산 함수의 반올림, Fire 생산/Dragon 해금 비용과 결합한다.

## DD Dragon 단계 37개 원본 실행 (2026-12-10)

- [단계 업그레이드 1~10 및 Dragon/Fire 탭 해금 37건](reports/dd-dragon-threshold-audit-20261210.md) · [고정 JSON](games/dd/dragon-threshold-samples.json) · `node --expose-internals games/dd/dragon-threshold-probe.cjs --check`.
- upgradeDragon 1~4는 Gold 소비, 5~10은 **보유 문턱만 충족하면 차감 없음**. 직접 함수 호출에는 현재 stage 검사가 없지만 UI/정상 진행에서 건너뛰기 가능성은 미검증. 후기 비용 모델에서 require와 spend 구분.

## DD Gold·Fire·Dragon 1800초 초기 궤적 (2026-12-11)

- [광부 single/bulk × Fire 강화1 사용/미사용 × 성체 Dragon 구매 정책 총 8개 30분 비교](reports/dd-gold-fire-dragon-1800s-20261211.md) · [고정 관측 480개](games/dd/gold-fire-dragon-policy-samples.json) · `node --expose-internals games/dd/gold-fire-dragon-policy-probe.cjs --check`.
- 150ms 초기 생산 캐시, 500ms 원본 적립 식, 클릭 1회/초 및 명시적 구매 호출. 초기 Dragon 해금 single 164초/bulk 173초; Fire 탭 single 501초/bulk 508초. 30분 종료 Miner 82. 모든 정책에서 Gold250만 미도달로 성체 Dragon 효과 미검증.
- 후속은 광부 구매 중단/저축으로 Dragon 성체 진입, Fire 2·4·5 강화와 Gold/s 원본 조건 결합.

## DD Adult Dragon 저축 정책 (2026-12-11)

- [광부 구매를 Fire 탭 해금 후 중단하는 4정책 × 4시간](reports/dd-adult-dragon-savings-14400s-20261211.md) · [원본 관측 480개](games/dd/adult-dragon-savings-samples.json) · `node --expose-internals games/dd/adult-dragon-savings-probe.cjs --check`.
- single에서 성체 Dragon 최초 진입 7,652초(Fire1 미구매) 또는 7,112초(Fire1 구매); bulk에서는 7,659.5초/7,119.5초. Fire1 구매에 따른 두 정책 모두 540초 단축 관측. Stage2 Fire/s ×100 원본 분기를 실제로 연결했다. 추가 Fire 강화2~5, 정상 UI와 3단계 진입은 미검증.

## TPT 전체 28개 reset 정적 지도 및 10개 추가 실행 (2026-12-11)

- [28개 doReset 함수의 원본 AST 효과 지도](reports/tpt-all-reset-effect-map-20261211.md) · [고정 JSON](games/tpt/all-reset-effect-map.json) · `node --expose-internals games/tpt/all-reset-effect-map.cjs --check`. 28개 모두 layerDataReset 호출 구문, 18개 keep.push, 13개 플레이어 직접 쓰기. AST 분석은 실행 검증이 아님.
- [추가 10개 원본 doReset×리셋 주체9×조건7=630회](reports/tpt-other-reset-callbacks-20261211.md) · [고정 결과](games/tpt/other-reset-callbacks-samples.json) · `node --expose-internals games/tpt/other-reset-callbacks-probe.cjs --check`. layerDataReset 호출238회, 보존 목록51회, id의 조건부 addPoints4회.
- 기존 5개 1,040회, 추가 10개 630회에 이어 **나머지 13개까지 936회 원본 실행**하여 총 28개 doReset 메서드의 **2,606회 격리 직접 호출**을 확보했다. [나머지 13개 보고서](reports/tpt-remaining-reset-runtime-20261211.md) · [고정 JSON](games/tpt/remaining-reset-callbacks-samples.json) · `node --expose-internals games/tpt/remaining-reset-callbacks-probe.cjs --check`. 이는 전체 rowReset/실제 저장·정상 진행 완료와 별개. 후속은 원본 layerDataReset까지 통합해 r/n/ge/h의 최종 저장 필드를 검증한다.

## 2026-12-11 성장 모델 중심 작업 첫 실적

- [6게임 12개 구간·65 정책 표준화](growth-models/segment-registry.json), [동일 구간 비교 29쌍](growth-models/policy-comparisons.json), [계산 보고서](reports/growth-segment-portfolio-20261211.md). 목표 시각 48개·미도달/미관측 17개, 16 비교 중 12개 양쪽 관측. **기존 7개 부분 실험을 표준화하고 신규 Shark 42초 원본 정책 실행 1개 구간을 추가**했으며 E4/M3·자동 밸런스 적격으로 승격하지 않았다.
- `node --expose-internals growth-models/build_registry.cjs --check`는 TPT 고정 원본 Decimal 캐시가 있는 원본 검증 CI에서 실행하고 `python growth-models/compare_policies.py --check`는 Python CI에서도 재실행한다. 규격·검증 [완료 조건](docs/growth-model-first-mining.md#8-산출물-구조-및-완료-기준-definition-of-done)을 준수한다.
- **다음 우선순위:** TPT 첫 프레스티지 `rowReset` 연쇄 전체 필드, DD Gold/Fire/Dragon Stage2 이후 정확한 중앙 생산식, CE/Shark/IMR/AD의 목표 이후 실제 연속 구간 확보. 기계 판독 정책 개수 증가 자체를 목적화하지 말 것.

## TPT 8계층 실제 원본 초기화 연쇄 실행 (2026-12-11)

- [E3 부분 통합 증거 24개](reports/tpt-early-integrated-rowreset-20261211.md) · [코드](games/tpt/early-integrated-rowreset-probe.cjs) · [고정 JSON](games/tpt/early-integrated-rowreset-samples.json). 초기 p/b/g/t/e/s/sb/sg의 원본 `startData`/`doReset`, 실제 `rowReset`/`layerDataReset`/`resetBuyables`, utils 초기화와 mod 항상보존 배열을 결합. 72/192/162회 호출. 본 테스트는 정상 도달 시각이나 원본 `doReset`의 지급·진입 조건은 실행하지 않음.
- TPT 다음 최소 완결 작업: **원본 정상 `doReset`과 `canReset`·프레스티지 gain → 점수 생산 시간 진행 → 실제 리셋 전후 회복 기준**을 한 구간에서 결합하고 최초 목표시간을 원본과 대조. M3 승격은 정상 진행·원본 참조 대조 후 검토.

## TPT 최초 P 요구·획득·원본 doReset 통합 (2026-12-11)

- [원본 p 획득 경계11개](reports/tpt-first-prestige-native-boundaries-20261211.md) · [고정 JSON](games/tpt/first-prestige-native-gates-samples.json) · `node --expose-internals games/tpt/first-prestige-native-gates-probe.cjs --check`. Points10→P1, 40→P2, 90→P3, 1000→P10; 11중8개 성공·3개 미달. original sc softcap 포함, 일부 global update/side row는 스파이/축소.
- **다음 실제 성장 모델 작업:** p의 실제 초기 생산 해금 `upgrade p11`의 원본 구매 조건 및 점수 생산 시간축을 연결하여 P 첫·둘째 Prestige까지 정상 경로/정책별 목표시간을 검증. 복원한 보상·게이트 전이와 최근 8계층 실제 rowReset 연쇄를 같은 시작 상태에서 결합. 실제 원본 플레이와 독립 대조 전 M3 승격 금지.

## Shark s1 원본 구매 후 Fish 유동성 비교 (2026-12-11)

- [42초 원본 3정책 비교와 잔고 역전](reports/shark-s1-investment-42s-20261211.md) · [고정 데이터](games/shark/early-s1-extended-samples.json) · `node games/shark/early-s1-extended-probe.cjs --check`.
- 레벨3 도달 17.5667초(동일), 첫 s1 구매21.7333초, 단발 구매의 기준선 대비 Fish 잔액 첫 역전25.9333초. 반복 s1 총18회 구매는 42초 내 잔액 역전 없음. 원본 실제 `updateTemp/calc`와 거래 함수를 사용하며 **30FPS 전틱 행동 정책은 가상**. 전체 Prestige/Core·후기·오프라인 미검증.
- Shark 다음 목표: 첫 Prestige 진입 이후 보상·리셋·재투자 정책과 이 s1 투자의 목표 시간 기회비용을 연결해 의미 있는 장기 구간으로 확장한다.

## TPT 첫 연속 성장 경로 확보: p11과 두 번째 P (2026-12-11)

- [원본 initialStartPoints→첫 doReset→p11 비용·실제 buyUpg→getPointGen→둘째 P](reports/tpt-p11-two-prestige-cycle-20261211.md) · [고정 JSON](games/tpt/first-p11-two-prestige-samples.json) · [코드](games/tpt/first-p11-two-prestige-probe.cjs). 시작 Points10, 첫 P1, p11 비용1 P, 구매 뒤 Points/s1. 25초×5정책: 즉시 구매 둘째 P10초, 2/5초 늦으면 12/15초, 미구매 관측 내 미도달. `--check`를 고정 원본 TPT CI에서 재생.
- 첫 원본 **연속 생산·구매·리셋 구간**이지만 전체 브라우저 `updateTemp`/업적·저장/정상 플레이 참조를 아직 검증하지 않아 M2. 다음: 실제 브라우저 tick·p11 UI 해금/업그레이드 비용 자동 temp 반영·리셋 후 총 Point 생산량을 원본 참조로 대조.

## IMR 초기 90초 Rank 이후 Muscler 정책 5개 (2026-12-11)

- [원본 VM 성장 경로](reports/imr-rank-muscler-90s-20261211.md) · [고정 JSON](games/imr/rank-muscler-investment-90s-samples.json) · `node games/imr/rank-muscler-investment-90s-probe.cjs --check`. 5개 정책에서 Rank-only 대비 Muscler1회 25.10초, 3회 38.45초 Mass 잔액 역전. 현재 최초 Rank/Muscler(최대3)까지만 확인했다.
- 다음: 원본 Rank2/3, 각 Rank 요구 Mass 및 reset 효과, 건물 자동화와 장기 Mass 스케일링을 원본 정상 해금 경로로 연결해 M3 후보 상태/목표를 검토. 숫자 부풀리기·가상 20FPS를 실제 플레이로 오해 금지.

## DD Fire2·4·5 Stage2 이후 4시간 경로 (2026-12-11)

- [14정책·1,680 원본 부분 경로 체크포인트](reports/dd-post-adult-fire-investment-14400s-20261211.md) · [소스 고정 JSON](games/dd/post-adult-fire-investment-samples.json) · `node --expose-internals games/dd/post-adult-fire-investment-probe.cjs --check`. 기존 4시간 성체 Dragon 상태 2종을 **가상 초기 상태로 주입**해 추가 4시간, 실제 source Fire2/4/5 구매·Gold/Fire 초기 계산 분기를 실행했다.
- Fire1 미구매·Fire2+4 vs Fire2+4+5: Gold 2천만 116초 vs147초(추가5는 31초 늦음), Gold 10억 5671초 vs2766.5초(추가5는 2904.5초 빠름). Fire1 기구매+2/4/5 Gold2천만 35.5초·Gold10억 717.5초. Stage3 Gold 1조 14개 정책 전부 4시간 내 미도달.
- **다음 구간 필수 원본 의존성:** Alchemy 해금·Gold 실제 소비와 Platinum 획득/강화/Gold·Fire 배율, 전체 updateSmall/updateLarge 오프라인·실제 DOM/UI. 이 자료만으로 게임 전체 Stage3 불능·최적 정책·M3 완료 주장 금지.

## CE 원본 CPU/Base 저축 정책 비교 (2026-12-11)

- [CE 240초 5정책의 원본 calcAll + shopBuy(5/0) 비교](reports/ce-cpu-base-purchase-order-240s-20261211.md) · [고정 JSON](games/ce/cpu-base-purchase-order-samples.json) · `node games/ce/cpu-base-purchase-order-probe.cjs --check`.
- CPU 우선 129.822초 CPU 구매·136.983초 Base 구매, Base 우선 저축 134.574초 Base·144.111초 CPU. 두 상품 최초 구매 완료 시각은 **7.128초** CPU 우선 정책이 빠르다. 원본 시작점·게임 내 함수가 고정됐지만 프로그램 자동 전환과 단일 구매 정책은 외부에서 설정하고 실제 UI/후기/사람의 클릭 속도를 검증하지 않았다.
- 다음: CE Base/CPU 투자 이후 Reboot→RP→Quantum 전환과 신뢰 가능한 원본 브라우저 체크포인트를 연결해 M3 판정 가능성 평가.

## Shark 최초 Prestige 의존성 독립 원본 실행 (2026-12-11)

- [강화 해금 경계·가격·Prestige 보상 보고서](reports/shark-first-prestige-dependency-20261211.md) · [고정 입력 22상태](games/shark/first-prestige-dependency-samples.json) · `node games/shark/first-prestige-dependency-probe.cjs --check`.
- 공식 SHA 고정 원본으로 s1 Lv.3 Fish100, s2 Lv.7 Fish1e6, s3 Lv.15 Fish1e21 첫 구매 경계를 18개 주입 상태에서 검증; 누적 Fish 1e35/36/37/40에서 Prestige 보상 0/1/2/17 확인.
- **다음 성장 시뮬레이션 우선:** Lv.5로 끝나는 기존 120초 기준선에서 Lv.7까지의 원본 행동 정책을 검증 → s2 구매 효과를 연결 → Lv.15/s3 → Prestige 누적 Fish1e36까지 구간 분할. 원본 성장 도달/소요시간을 주입 상태로 대체해 M3 승격하지 않는다.
