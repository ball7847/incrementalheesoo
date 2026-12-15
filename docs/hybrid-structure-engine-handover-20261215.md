# 2026-12-15 하이브리드 성장구조 설계 엔진 — 실구현 인수인계

우선 참고: [최종 성장구조 설계 목표](whole-game-growth-design-objectives.md), [개발 로드맵](../ROADMAP.md), [앞선 P1~P9 구현 현황](p1-p9-mining-engine-handover-20261215.md). 신규 개발 내역 #192~#199는 아래와 같다. PR HEAD 및 CI는 언제나 최신 상태 재조회가 우선이다.

## 실제 코드 및 원본 증거

| PR | 코드·기능 | 검증 경계 |
|---|---|---|
| [#192](https://github.com/ball7847/incrementalheesoo/pull/192) | 마일스톤 생산배율 효과·환생 시 효과 소멸 | 가상 경제, 원본 마일스톤 공식 아님 |
| [#193](https://github.com/ball7847/incrementalheesoo/pull/193) | 자동화·유료 레이어·마일스톤·예약 환생 **하이브리드 이벤트 점프** | 정확 고정틱 비교, 잔고 의존/비선형은 거부 |
| [#194](https://github.com/ball7847/incrementalheesoo/pull/194) | 유료 레이어 비용 × 생산배율 2차원 후보/파레토 탐색 | 최대100개 사용자 후보, 시간오차·종단재화 한정 |
| [#195](https://github.com/ball7847/incrementalheesoo/pull/195) | **Shark 고정 원본** 23자동화 × 14주입상태 = 322개 unl() 결과를 VM 직접 실행 | 정상 플레이 도달·최초 해금시각 미확인 |
| [#196](https://github.com/ball7847/incrementalheesoo/pull/196) | 가속 실행에서 최대100개 **사용자 지정 체크포인트**의 전체 상태 저장 | 고정틱 상태·사건 비교, 원본 실측시각과 혼동 금지 |
| [#197](https://github.com/ball7847/incrementalheesoo/pull/197) | 로컬 JSON 파일을 읽는 오프라인 타임라인 HTML/JS 뷰어 | 서버 업로드/원본 실행/공식 패리티 주장 없음 |
| [#198](https://github.com/ball7847/incrementalheesoo/pull/198) | 자동화·배율·유료 레이어·반복 환생이 혼합된 **동적 합성경제 실측 성능 대조** | 짧은 fixed↔fast 둘 다 실측, 장기 fast만 실측 |
| [#199](https://github.com/ball7847/incrementalheesoo/pull/199) | 지정 시점 수동 구매 시도/성공/실패와 자동화·환생 통합 | 선언된 입력 정책만, 사람 실제 손동작시간 미측정 |

## 재현 가능한 사용자 흐름

1. JSON 경제: base/producer/action 비용 및 생산, 마일스톤·신규 레이어·자동화·환생·조건부 유지가 선언된 테스트 경제를 작성.
2. 고정틱 실행과 선택적 accelerated=true 실행을 동일 초기 상태·정책·tick로 비교. 더 긴 시뮬레이션은 max_ticks와 max_evaluations를 반드시 명시하여 자원 한계를 둔다.
3. checkpoint_times에 최초 자동화·핵심 레이어·환생 전후 등 **대표 검증 시각**만 입력. 모든 구매시각/원본 모든 틱 추적이 목표가 아니다.
4. CLI가 JSON 사건 목록과 checkpoint_snapshots를 생성하면 tools/structural-timeline-viewer.html을 브라우저로 열고 JSON을 불러와 사건 종류별로 확인.
5. 목표시간 다중 조건에 대한 한정 후보 탐색은 자동화 단일 비용, 레이어비용×마일스톤배율로 나누어 사용. 적격 없음/null과 부작용을 지우지 않는다.

```sh
python -m unittest discover -s tests -v
python -m balance.structural_scenario_cli balance/examples/automation-layer-prestige-scenario.json --output timeline.json
python -m balance.structural_hybrid_benchmark --baseline-ticks 10000 --game-days 28 --output benchmark.json
node games/shark/automation-unlock-vectors.cjs
```

위에서 추가로 구현한 명령은 각 PR의 최신 CI/병합 여부가 확인된 환경에서 실행한다. 원본 JS 직접 검사는 별도 고정 SHA 소스 디렉터리(../work)가 필요하다.

## 제품 목표 대비 남은 핵심 결손

- **P1**: Shark 23자동화의 실제 최초 해금/구매/활성·작동시각은 아직 미관측. TPT 31개 layerShown 판정은 UI 표시일 뿐 리셋 가능/정상 진행 불명. CE Quantum은 capacity 비용이며 일반 차감과 다르다. DD/IMR/AD의 동일 시스템도 중요 전환점별 원본 근거 보강 필요.
- **P2/P3**: 원본 동적 비선형 생산, 하드캡과 자동화·마일스톤 복합 효과, 시간 의존 보상·연쇄/자동 환생, 오프라인 지연/시계는 가속 경로에서 승인되지 않았다. 안전한 고정틱 fallback과 원본 대표 체크포인트를 더 확장해야 한다.
- **P4/P5**: 현재 입력된 수동 구매는 목표 정책/시도 기록이지 실제 인간 조작 시간의 관측이 아니다. 자동화 미구매 방치 기준과 수동 플레이 기준은 달라야 한다.
- **P6/P7**: 두 축 비용/효과 Pareto는 제한된 후보 조합이다. 전체 신규 레이어·강화·자동화·환생을 A/B/C 조합으로 함께 생성하고 2~5회 반복 초기화 주기·최종 엔딩·부작용을 검증하는 실제 전체 설계기는 아직 미완성.
- **P8~P10**: 6게임 핵심 원본 전환점의 정규화 매핑·대표 상태 교차검증·사용자 게임 적용 가이드·전용 도구 UI 필요.

## 정량적 사실을 변환하지 말 것

- 기존 원본 마이닝 기록 247개/관계170개는 소스 인벤토리이며 실행 가능한 요소 수와 다르다.
- 기존 E4/M3 제한 검증 구간 2개, 원본 게임 **전체 동등성 인증 0개**, 엄격 **자동 밸런싱 적격 0개**. 신규 합성경제 CI가 이 수치를 바꾸지 않는다.
- 사용자의 Shark Incremental 첫 엔딩까지 28일은 **비최적 플레이의 현실 시간**이다. 장기 시뮬레이터의 가상 28게임일, 원본 30FPS, 오프라인 생산 환산, 인간 손 조작시간이 아니다.
- 원본 사용자 게임에 새로운 수치·성장 규칙을 자동 반영하려면 명시된 승인 조건을 따라야 한다.

## 다음 PR 우선순위

1. 최신 #198/#199 CI 10/10 통과 시 병합. 단위 실패는 해당 최신 HEAD에서 수정·재검증하고 상태를 인수인계에 반영.
2. 새 수동 입력 시나리오를 기존 자동 구매와 A/B/C로 비교하되, 실측 클릭 수·수동시간은 구분하고 불가능한 환생 스케줄은 실패로 공개.
3. 동적 생산율이 시간에 따라 바뀌는 실제 원본 대표 시점에서 P1 source→P2 schema→P3 이벤트 경계 매핑을 엄격 검증.
4. UI에서 신규 콘텐츠 비용·효과·목표시각 후보를 편집하고 시뮬레이션을 반복할 수 있게 연결하되, 지원하지 않는 원본 룰은 원본인 척 실행하지 않는다.
