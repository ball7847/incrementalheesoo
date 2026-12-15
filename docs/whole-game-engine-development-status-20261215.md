# 2026-12-15 전체 성장구조 설계 엔진 — 개발 인수인계

기준: [최종 목표 계약](whole-game-growth-design-objectives.md), [로드맵](../ROADMAP.md). 실제 GitHub PR/CI 상태는 이어서 재조회한다. 본 문서는 검증·병합의 대체 증거가 아니다.

## 개발 작업과 정확성 경계

| PR | 구현/연구 대상 | 검증 경계 |
|---|---|---|
| [#167](https://github.com/ball7847/incrementalheesoo/pull/167) | 고정 생산율 다음 이벤트 점프 | 합성 구간, 원본 전체 아님 |
| [#168](https://github.com/ball7847/incrementalheesoo/pull/168) | 6게임 247레코드/170관계 시스템 마이닝 감사 | 근거 인벤토리, 실행 규칙 아님 |
| [#169](https://github.com/ball7847/incrementalheesoo/pull/169) | 자동화/레이어/마일스톤/초기화 상태 전이 | 가상 경제 기초 |
| [#170](https://github.com/ball7847/incrementalheesoo/pull/170) | CE 8개 자동화 원본 계약 | capacity 비용과 잔액 차감 구분 |
| [#171](https://github.com/ball7847/incrementalheesoo/pull/171) | 고정 생산율 방치 시뮬레이터+마일스톤 이벤트 점프 | 정확 Decimal·idle 한정 |
| [#172](https://github.com/ball7847/incrementalheesoo/pull/172) | 자동화 해금→구매→활성→주기적 자동 행동 | 고정틱·가상 경제 한정 |
| [#173](https://github.com/ball7847/incrementalheesoo/pull/173) | CE Qubit capacity 점유 계산 | 실제 구매/해금시간은 미검증 |
| [#174](https://github.com/ball7847/incrementalheesoo/pull/174) | 재화/강화/마일스톤/레이어/자동화 reset-keep 행렬 | 실제 원본 보존조건과 별도 |
| [#175](https://github.com/ball7847/incrementalheesoo/pull/175) | 현실/온라인/오프라인/수동 시간 분리 | 오프라인 배율 명시 입력 필수 |
| [#176](https://github.com/ball7847/incrementalheesoo/pull/176) | 목표시간 기반 신규 flag 마일스톤 게이트 후보 | 제한 후보/방치 정책 한정 |
| [#177](https://github.com/ball7847/incrementalheesoo/pull/177) | 자동화 도입 전후 정책 비교 | 무구매 기준은 수동 최적 대조 아님 |
| [#178](https://github.com/ball7847/incrementalheesoo/pull/178) | 다중 리셋 명시 순서/단계별 상태 | 원본 연쇄순서는 아직 미검증 |
| [#179](https://github.com/ball7847/incrementalheesoo/pull/179) | 자동화 1개씩 제거 ablation | 구간/정책 한정, 최적성 미입증 |

## 변하지 않는 기준

- 원본 구매시각 전수 재현은 목표가 아니다. 자동화·레이어·환생·마일스톤·초기화·오프라인의 핵심 원본 함수/조건과 대표 경계만 대조한다.
- 사용자 Shark Incremental의 28일은 실제 비최적 플레이의 현실 경과시간이다. 게임초/온라인 시간/최적시간으로 자동 변환하지 않는다.
- 기존 인벤토리 247건은 실행 가능한 게임 요소 247개가 아니다. 기존 제한 E4/M3 2구간·전체 게임 인증0·엄격 자동 밸런스 적격0 불변.
- 새로운 게임의 수치·규칙은 사용자 승인 전에 확정/반영하지 않는다. 검증되지 않은 기능은 null 또는 not_supported.

## 재개 순서

1. PR #174~#179 포함 미병합 작업의 최신 HEAD 전체 CI 10종과 mergeable 확인, 성공한 범위만 squash merge. 과거 성공 로그를 최신 수정 HEAD 인증으로 사용하지 않는다.
2. P1 원본 6게임의 자동화 발동 순서, 레이어 게이트/실제 진행, 환생 보상·조건부 보존·연쇄 초기화, 마일스톤과 오프라인 규칙을 SHA/함수/경계/반례로 보강.
3. P2/P3 통합: 새 구조 상태를 범용 생산/가격 엔진과 안전한 이벤트 큐에 연결하고, 복합/비선형은 고정틱 fallback. 이벤트 순서·잔액·생산율·보존을 차등 검증.
4. P4~P7: 수동/방치/오프라인 정책 비교, 신규 업그레이드·자동화·레이어/환생·마일스톤을 목표시간/조작 부담/ablation/부작용으로 공동 설계.
5. P8~P10: 선택적 원본 대표 전환점 검증, 성능/오차 실측, UI/CLI/JSON 통합, 원본 인증과 합성 검증 별도 보고.

## 기본 재현 명령

```sh
python -m unittest discover -s tests -v
python -m balance.system_mining_matrix --output /tmp/six-system-matrix.json
python -m balance.ce_automation_contract --output /tmp/ce-automation-contract.json
python -m balance.automation_policy_compare balance/examples/automation-lifecycle-two-policy.json --output /tmp/policies.json
```

마지막 두 명령은 해당 구현 PR이 병합된 뒤 실행한다. 실제 원본 게임의 SHA 고정 런타임 검사와 합성 Python 테스트는 분리해 취급한다.
