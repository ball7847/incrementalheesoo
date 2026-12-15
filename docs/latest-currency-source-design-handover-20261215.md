# 2026-12-15 최신 인수인계 — 재화 흐름·대표 시계·후보 교체

> 이 문서는 최신 분기 작업의 연결 지점이다. 실제 PR 상태와 SHA/CI는 작성 시점 스냅샷이며 재개할 때 다시 조회한다. 정식 기준은 `main`과 전체 CI 10개 모두 성공한 커밋이다.

## 구현 순서와 검증 게이트

1. [#267](https://github.com/ball7847/incrementalheesoo/pull/267): 합성 런타임 `currency_ledger` (생산, 수동·자동 구매 지출, 레이어/자동화/속도 지출, 환생 보상, 리셋 손실)와 기존 후보 평가기 연동. `added_currency_flow_audit.py`에서 신규 재화가 **같은 정책 안에서 양의 유입과 구매 지출을 모두 경험**했는지 판정. 기존 종합 설계 검수와 로컬 UI에 연결. 회귀/HTTP 테스트.
2. [#268](https://github.com/ball7847/incrementalheesoo/pull/268): 6게임 동결 대표 체크포인트의 SHA와 원본 JSON 관측 필드를 **매 요청마다 재검증**해 로컬 UI에 조회만 제공. 출처 교체 입력 불허.
3. [#269](https://github.com/ball7847/incrementalheesoo/pull/269): 최상위 후보가 정적 선행조건 순환/재실행 불일치로 막힌 경우, 나머지 정렬된 적격 후보를 검사해 검토 가능한 후보를 선택. 검증 실패 후보는 기각 기록 유지.
4. [#270](https://github.com/ball7847/incrementalheesoo/pull/270): 기존 동결 6게임 JSON으로부터 대표 성장 사건 **10→22건** 확장. Shark Prestige/p1, TPT p11 이후 이벤트, DD Dragon/Fire/Alchemy, IMR Rank/Muscler, CE Money/digit, AD Dimension 구매 **수량만** 기록. AD 구매의 실제 timestamp는 모름.

**중요한 의존 순서**: #267 → #268 → #269 → #270. 후속 PR은 앞 PR HEAD에서 생성했으므로 순서가 바뀌면 diff/CI의 의미가 달라질 수 있다. 각각 모든 GitHub Actions 10/10 통과를 확인하고 mergeable/head SHA를 재검사한 뒤 병합한다. 최종 main push CI와 열려 있는 PR을 별도로 확인한다.

## 재현 명령

```bash
python -m unittest discover -s tests -v
python -m balance.added_currency_flow_audit balance/examples/added-currency-flow-audit.json
python -m balance.structural_design_review balance/examples/added-currency-flow-audit.json
python -m balance.marginal_contribution_audit balance/examples/marginal-contribution-audit.json
python growth-models/source_event_checkpoint_index.py --check
python -m balance.structural_web_app --port 8766
node --check web/structural-workbench/app.js
```

`balance/examples/source-checkpoint-catalog.json`은 UI 전용 빈 `{}`이고, 실제 원본 검증은 `growth-models/source-event-checkpoints.json`에 기록된 파일 바이트 SHA·경로·값을 확인한다.

## 정확성 및 미완료

- 6게임 전체 원본 게임 인증 **0**; 엄격 자동 밸런싱 적격 **0**. 과거의 E4/M3 한정 대표 2구간을 전체 인증으로 바꾸지 않는다.
- 실제 Shark 28일 경험은 비최적 현실 경과이며 게임초, human active time, 최적 효율로 변환하지 않는다.
- 신규 재화의 실제 생산/소비는 **합성 시뮬레이션 원장에 한함**. 초기 잔액이나 reset wipe를 유효한 흐름으로 취급하지 않는다.
- 원본 22건은 **선별된 체크포인트**일 뿐 모든 레이어/마일스톤/자동화/리셋의 전수 검증이 아니다. CE/TPT/DD/Shark/IMR/AD가 공유하는 통일 현실 시간 지표가 없다.
- 남은 작업: 원본 자동화 최초 실행과 초기화 전후 보존을 **원본 소스 및 정책 SHA**와 연결, 긴 합성 런타임의 고정/하이브리드 수치 보존 검증 확대, 신규 콘텐츠 도입의 시간·효율·행동 부담 기여도 추가. 원본 및 사용자 게임 코드·규칙 자동 변경 금지.

## 추가 PR #271 — 원본 자동화 소스 시계 비교

[#271](https://github.com/ball7847/incrementalheesoo/pull/271)은 Shark 23개 초기 상태 간격, Calculator Evolution Quantum 7개 소스 tick/phase, DodecaDragons 3개 nominal 500ms 콜백 규칙을 SHA 고정 원본 JSON에서 추출해 로컬 UI에서 비교한다. 총 **33개는 소스 규칙/초기값**이지 실제 해금 또는 작동 시간 관측값이 아니다. DD `script.js` 배포 SHA 충돌, CE 현실 초 변환 불가, 미포함 TPT/IMR/AD의 자동화 부재 주장 금지를 유지한다. 전체 10개 Actions 성공 확인 후 #270 병합 다음에 #271을 병합한다. 재현: `python growth-models/source_automation_clock_contracts.py`, `python -m unittest discover -s tests -p 'test_source_automation_clock_contracts.py' -v`.

## 후속 #272~#275

[환생/회계 최신 인수인계](docs/latest-reset-accounting-handover-20261215.md)의 exact ledger reconciliation, same-tick reset audits, original injected reset evidence, multi-policy report를 참조한다. 의존 PR 순서는 #272→#273→#274→#275. 
