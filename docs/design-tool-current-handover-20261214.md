# 성장 구조 설계 도구 — 검증 경계 및 다음 개발 인수인계 (2026-12-14)

## 첫 원본 경제 모델 대응: TPT 새 게임 Points10과 환생 후 0 분리

[TPT 최소 대응 모델과 50ms 불일치 보고서](tpt-bounded-p11-model-comparison.md) · 경제 스키마 `currencies.points.initial=10`, `reset_to=0`. 첫 P→p11은 원본 UI 시각과 맞지만 두 번째 P는 10.00/12.00게임초로 원본 10.05/12.05보다 0.05초 이르다. **정확한 원본 효과·틱·UI 순서 확인 전에는 자동으로 +0.05 보정하거나 M3 인증을 추가하지 말 것**. 해당 모델은 단순화한 신규 설계 경제이며 원본 6게임 완전 동등성 검증이 아니다.

## 두 번째 원본 연결 파일: Shark 두 번째 Prestige M2 자료

[Shark 공식 원본 6,387.1 → 8,492.9/12,774.3게임초 관측 변환](shark-source-observation-adapter.md) · `python growth-models/shark_to_balance_observations.py --policy buy-p1`. 실제 프레스티지 **가능 시각과 UI 리셋 시각의 0.1초 차이**를 유지한다. 이 2회차 소스 자료는 M2이고 별도 첫 s2 E4/M3 범위 인증과 섞지 않는다. 대응하는 실제 Shark 경제 모델의 독립 검증은 아직 필요하다.

## 첫 원본 연결 파일: TPT 공식 UI 관측값 변환

[고정 원본 TPT 1.3.1 P→p11→P 경로 어댑터](tpt-source-observation-adapter.md) · `python growth-models/tpt_to_balance_observations.py --policy buy-now`. 원본 UI 이벤트의 0/10.05/12.05게임초 및 no-p11 25초 검열을 `compare-observations` 입력 계약으로 그대로 변환한다. **사용자 경제 모델 자체는 아직 원본 TPT 경제 및 UI 50ms 캐시/딜레이를 재현하지 않으므로** 모델 오차 검증은 추후 별도 구현해야 한다. 자료 어댑터 성공으로 신규 E4/M3나 자동 밸런스 승인을 추가하지 않는다.

## 최종 목적

6종 증분형 게임의 원본 소스·실행에서 검증한 성장 법칙을 **사용자 신규 게임의 설계 입력값**으로 전환한다. 설계 도구는 목표 성장 시각, 구매/환생 이벤트, 재화 생산 및 리셋 유지 규칙을 받아 수치 후보를 계산하고, 조건별 반례와 오차까지 표시해야 한다. 아직 정상 원본 게임 6종의 전체 밸런스 재현이나 자동 수치 승인은 불가능하다.

## 두 개발 레일을 분리한다

**레일 A — 신규 경제 설계 엔진**

- `python -m balance simulate`: JSON 경제의 틱별 결정론 시뮬레이션.
- `design`, `fit`, `design-grid`: 한 변수 및 2~3개 변수의 유한 범위 성장 목표 탐색.
- `policy-portfolio`, `design-robust`: 복수 행동 정책의 실제 구매·환생 시간 비교와 정책별 목표 검증.
- `prestige:<id>#N`: N번째 리셋의 게임 시작 후 누적 시각. `cycle:<id>#N`: N번째→N+1번째 환생 사이 간격.
- `balance/examples/two-layer-prestige-economy.json`: 1차 환생 보상 cores를 유지하면서 상위 crystals→insight 환생까지 검증하는 **인위적 테스트 경제**. 외부 6게임 데이터를 재현한 예제가 아님.
- 설정 JSON 출력은 엔진이 탐색한 **초안**이며 외부 게임의 실제 가격/레벨 계수 검증과 별개다.

**레일 B — 원본 증거와 모델의 연결**

- `python -m balance compare-observations`: **시작 상태 ID, 행동 정책 ID, 게임초 단위가 명시된** 이벤트 관측값과 신규 모델 이벤트 시각을 비교한다.
- 관측된 이벤트의 오차는 `모델 도달시각 - 관측 도달시각`이고, 허용 시간 오차를 초 단위로 별도 지정한다.
- 관측 종료까지 미도달은 **우측 검열(right-censored)** 상태로 둔다. 미관측 이벤트를 추정 시각이나 0초로 만들지 않는다.
- 선택 `--verify-evidence-root`: 파일을 실제 읽고 SHA-256 바이트 일치 여부만 검사한다. 해시 일치가 **원본 게임 실행/시나리오 동일성/모델 정합성**을 증명하지 않으므로 `original_runtime_verified=false` 유지.
- 저장소 기존 원본 확인 경로: `growth-models/verified-m3-segments.json`, `games/shark/second-prestige-7200s-summary.json`, `games/tpt/tpt-offline-limit-boundaries-summary.json` 및 원본 6게임 보고서. **이 자료의 시간축·초기 조건·UI 동작을 신규 모델의 시뮬레이션 정의로 자동 복제할 수는 없다.**

## 이번 연결 작업의 PR

| 기능 | PR | 범위 |
|---|---|---|
| 2계층 환생 회귀 예제 | [#124](https://github.com/ball7847/incrementalheesoo/pull/124) | 인위적 경제의 상태 전이·보상 보존 |
| 관측 시간 대조 | [#125](https://github.com/ball7847/incrementalheesoo/pull/125) | 출처 선언·동일 시작 조건·관측/검열 구분 |
| 관측 증거 파일 SHA 검증 | [#126](https://github.com/ball7847/incrementalheesoo/pull/126) | 선택적 바이트 검증, 원본 인증 아님 |
| 환생 간격 목표 | [#127](https://github.com/ball7847/incrementalheesoo/pull/127) | 누적 시간과 N→N+1 주기 구분 |

PR의 병합/CI 최신 상태는 **실제 GitHub에서 재조회**한다. PR 생성 시점 기준으로 #124는 HEAD CI 7/7 후 main에 병합됐고, #125~#127은 선행 기능 의존 관계가 있다. 후속 병합 여부를 문서 작성 시점의 정보만으로 단정하지 않는다.

## 재개 체크리스트

1. 열린 PR과 최신 head SHA를 조회한다. HEAD의 Python validation 및 모든 원본 회귀 CI가 성공했는지 확인한다. 수정 커밋 이전의 CI 성공은 인정하지 않는다.
2. #125→#126→#127 순서대로 선행 병합 및 base를 `main`으로 재설정하여 병합한다. 안전한 경우 `merge` 방식으로 선행 커밋 계보를 보존한다.
3. `python -m unittest discover -s tests -v`, `python -m balance simulate balance/examples/two-layer-prestige-economy.json --summary`, `python -m balance policy-portfolio balance/examples/two-layer-prestige-economy.json balance/examples/two-layer-policies.json`로 두 계층 경제를 확인한다.
4. 독립 동결 원본 자료를 선택하고, **시작 저장 상태·동작 정책·틱/게임초·브라우저 빌드 SHA·원본 실행 이벤트 JSON**을 함께 기술한다.
5. 최소 1개 한정된 성장 구간을 신규 `balance` 모델로 대응시키되, 효과 순서/구매 비용/보상/틱/UI 지연이 불일치하면 그 구간은 M2 또는 검증 부족으로 남긴다. 시간 오차 경계·검열·반례를 드러낸다.
6. 참조용 외부 증거의 바이트 SHA 검증과 **원본 자체를 독립 재생해 확인하는 과정**은 별도다. 실제 독립 참조가 없으면 E4/M3나 자동 밸런싱 인증에 올리지 않는다.

## 하지 말아야 할 것

- 독립 테스트 경제 `two-layer-...`의 결과를 Shark/TPT/CE/DD/IMR/AD의 원본 측정치로 표현하지 말 것.
- 짧은 단일 정책의 시간 목표 충족을 모든 정책/장기 경제 최적화 결과로 일반화하지 말 것.
- 원본 소스에서 게임 시간과 실제 사람 플레이 시간을 동일시하지 말 것.
- 기존 정규화 레코드, 공식 부분 M3 구간 및 원본 고정 데이터의 규모를 이번 신규 설계기 작업만으로 증가했다고 보고하지 말 것.
- 검열된 관측을 가짜 실제 사건 시간으로 대체하지 말 것.

**검증 완료 전 유지되는 보수적 집계:** 범위 제한 E4/M3 인증 2구간, 전체 게임 인증 0종, 엄격 자동 밸런싱 적격 0종. 새로운 사용자 경제 설계 모듈의 테스트 성공은 해당 집계를 바꾸지 않는다.
