# 2026-12-15 개발 인수인계 — 회계 정합성/환생 전후 검증

> 프로젝트: `ball7847/incrementalheesoo`. 새 대화 재개 시 `AGENTS.md`, `docs/whole-game-growth-design-objectives.md`, `ROADMAP.md`, 이 문서를 읽고 GitHub main 최신 SHA/PR/CI를 직접 조회한다.

## 구현 묶음 (의존 순서)

1. [#272](https://github.com/ball7847/incrementalheesoo/pull/272): `balance/currency_ledger_conservation.py`가 모든 합성 재화별 정확한 보존식(초기잔액 + 실제 생산 + 환생 보상 − 구매 지출 − 초기화 손실 = 최종잔액)을 검사한다. 불일치, NaN, 미정의/누락 필드/음수 값은 오류. 합성 포트폴리오가 모든 재화의 최종잔액과 보존 결과를 노출한다.
2. [#273](https://github.com/ball7847/incrementalheesoo/pull/273): `balance/reset_transition_audit.py`는 **실제 실행된 같은 순간**의 환생 전·후 대상 상태, 조건부 보존, 보상, 지정 외 필드 변경 금지를 검증한다. 타임스탬프는 합성 게임초일 뿐 원본 플레이 시각이 아니다.
3. [#274](https://github.com/ball7847/incrementalheesoo/pull/274): TPT, CE, AD에서 **원본 주입 상태**를 비교한 동결 JSON의 10가지 초기화 사례/25개 필드를 SHA와 값 대조로 재검증하고 로컬 UI에서 읽기 전용으로 조회한다. TPT rowReset 외부 절차 일부, CE 정상 진도, AD 외부 객체·플레이 시간은 검증된 게 아님.
4. [#275](https://github.com/ball7847/incrementalheesoo/pull/275): `balance/reset_design_audit.py`에 합성 후보/정책별 초기화 횟수(명시·자동), 보존·제거 항목, 재화별 보상, 정확 잔액 정합성 결과를 집계해 CLI/로컬 UI에 제공한다. 평가되지 않은 정책은 0이 아니라 `null`이다.

**반드시 #272→#273→#274→#275 순서**로 각 HEAD의 CI 10개 전부 성공 및 PR mergeability를 확인한 뒤 병합한다. 병합 후 최신 `main` SHA 자체의 후속 CI도 별도로 확인한다. 문서 갱신 #276은 최후에 병합한다. PR #275는 #274를 포함하는 계층형 분기이다.

## 재현

```bash
python -m unittest discover -s tests -v
python -m unittest discover -s tests -p 'test_currency_ledger_conservation.py' -v
python -m unittest discover -s tests -p 'test_reset_transition_audit.py' -v
python -m unittest discover -s tests -p 'test_original_reset_boundary_catalog.py' -v
python -m unittest discover -s tests -p 'test_reset_design_audit.py' -v
python growth-models/original_reset_boundary_catalog.py
python -m balance.reset_design_audit balance/examples/reset-design-audit.json
python -m balance.structural_web_app --port 8766
node --check web/structural-workbench/app.js
```

## 남은 핵심 작업

- **원본 직접 실행의 초기화·보존·해금 연결**: 지금은 TPT/CE/AD 소스 주입 상태와 합성 런타임 감사가 별개다. 정상 원본 시작에서 특정 이벤트를 도달한 정책, 저장/오프라인 차이, 자동화 최초 실제 발동을 증거 SHA 및 동일 시계로 확보해야 한다.
- **장기 성장 궤적**: 다중 환생·레이어·자동화가 얽힌 수일~수주 게임초 합성 시뮬레이션은 안전 점프/정밀 비교 범위가 더 필요하다. 사용자 Shark 현실 28일을 모델 게임초나 최적 시간으로 보정하지 않는다.
- **성장구조 설계 완성도**: 새 생산기·강화·재화·자동화·레이어·마일스톤의 내용/타이밍과 조작 부담/기여도/회복시간을 결합하는 검토 도구. 신규 경제 콘텐츠 실사용은 소규모 합성 검수이며 유용성/최적성이 검증된 것은 아니다.
- **원본 근거 판정 유지**: E4/M3 범위제한 대표 2구간, 전체 원본 게임 인증 **0**, 엄격 자동 밸런스 적격 **0**. 사용자 게임의 새 규칙이나 수치를 승인 없이 확정·변경하지 않는다. DD 배포 소스 충돌, CE tick 시간변환 불가능, AD 주입 reset의 외부 mocks 등 증거 한계를 유지한다.

기존 [#267~#271 마이닝/설계 인수인계](latest-currency-source-design-handover-20261215.md)와 함께 읽는다. 작업 완료/미완료 구분은 PR 병합 여부와 CI 결과를 기준으로 한다.
