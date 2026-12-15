# 2026-12-15 P1~P9 마이닝·통합 엔진 추가 개발 인수인계

기존 [전체 목표](whole-game-growth-design-objectives.md) 및 [이전 개발 인수인계](whole-game-engine-development-status-20261215.md)에 이어지는 최신 코드/증거 경계 보고서이다. PR 완료 여부는 해당 최신 HEAD와 CI를 재조회한다.

## 이번 개발 산출물

| PR | 구현 범위 | 정확한 제한 |
|---|---|---|
| [#181](https://github.com/ball7847/incrementalheesoo/pull/181) | 예약 환생/자동화/레이어/마일스톤의 단일 고정 틱 실행 | 명시적 시각/가상 경제만 |
| [#182](https://github.com/ball7847/incrementalheesoo/pull/182) | 일정 생산율 하드캡 경계 고속 점프 | 방치/정확 Decimal 한정 |
| [#183](https://github.com/ball7847/incrementalheesoo/pull/183) | 원본 TPT 28 doReset AST와 5+10+13 원본 VM callback 교차검증 | 28개 최종 저장상태 인증 아님 |
| [#184](https://github.com/ball7847/incrementalheesoo/pull/184) | 원본 TPT 24 시나리오 × 초기8계층 × 13필드 = 2,496개 전후 비교 | 같은 값은 항상 보존 규칙 아님 |
| [#185](https://github.com/ball7847/incrementalheesoo/pull/185) | TPT 원본 31 layerShown × 17 주입 상태 = 527 표시 판정 | UI 표시 ≠ 실제 해금·리셋 가능 |
| [#186](https://github.com/ball7847/incrementalheesoo/pull/186) | Shark 원본 23 자동화 첫 비용·30FPS간격·레벨 상한 | 해금/구매/발동시각 미확인 |
| [#187](https://github.com/ball7847/incrementalheesoo/pull/187) | 짧은 동일 조건 고정틱 대비 고속 구간 실측 + 합성28 게임일 | 장기 고정틱 실측 배율 없음 |
| [#188](https://github.com/ball7847/incrementalheesoo/pull/188) | 가상 경제·구조·환생 JSON 입력→사건 JSON 결과 CLI | 원본 전체 게임 번역 아님 |
| [#189](https://github.com/ball7847/incrementalheesoo/pull/189) | 유한 자동화 가격 후보의 최초 활성/최초 실행 시각 동시 목표 | 가격 단일차원, 최적성 미입증 |

## 현재 변하지 않는 검증 경계

- 원본 인벤토리 247건과 관계 170건은 소스 기록이며 실행 가능한 경제 요소 247개가 아니다.
- 원본 전체 6게임 동등성 인증 0, 엄격 자동 밸런싱 적격 0. 기존 제한 E4/M3 구간 2개를 신규 합성 경제 테스트로 승격시키지 않는다.
- Shark 첫 엔딩까지 실제 걸린 28일은 비최적 플레이의 현실시간이다. 합성 28 게임일 벤치마크, 원본 연속 게임시간, 인간 수동시간과 같게 만들지 않는다.
- TPT 원본 28 doReset callback 실행은 조건 주입 VM 검사다. 초기 8개 계층 24개 실제 rowReset 통합 상태만 별도 표본이 있다.
- Shark 23자동화 초기 원본 간격은 최초 해금/활성/작동시간의 증거가 아니다.
- CE Qubit capacity 예약 비용과 일반 잔액 차감 비용을 혼동하지 않는다. 미확인 규칙의 자동 게임 반영 금지.

## 다음 개발의 우선순위

1. P1: TPT 실제 layerShown + canReset + rowReset + 보존 조건을 대표 저장/게임 상태에서 하나의 원본 사건으로 대조. Shark 자동화 23개 중 핵심 초기 항목부터 최초 해금→구매→활성→실행, 첫/반복 Prestige의 초기화와 오프라인 시계를 고정 원본으로 확인.
2. P2/P3: 위에서 확인한 사건만 범용 Layer/Automation/Reset/Milestone/Unlock으로 맵핑. 동적 생산·자동화 트리거·상한·오프라인·환생이 발생하는 경계 사이에서만 증명 가능한 이벤트 점프, 나머지는 정밀 고정틱 fallback. 대표 사건·잔고·생산율·보존 행렬과 CPU 대조.
3. P4/P5: 현실·게임·수동입력 시간을 분리하고 실제 정책별 동일 시나리오로 자동화 도입 전후를 평가. 신규 자동화의 해금/구매/활성/실행 목표 및 수동 조작량을 동시에 분석.
4. P6/P7: 신규 레이어·환생·마일스톤·자동화·강화의 A/B/C 조합 설계, 최초·다음·반복 초기화 주기, 보존/복구, 데드 콘텐츠 및 인접 업그레이드 지연 ablation과 다목표 검증.
5. P8~P10: 6개 원본 대표 전환점 선택적 패리티, 오차·CPU 리소스 예산, 완성된 JSON/CLI/UI로 연결. 새 경제 규칙은 사용자 승인 전에 채택하지 않는다.

## 검증 명령

```sh
python -m unittest discover -s tests -v
python -m balance.tpt_reset_evidence --output /tmp/tpt-reset-evidence.json
python -m balance.tpt_reset_field_deltas --output /tmp/tpt-reset-fields.json
python -m balance.tpt_layer_visibility --output /tmp/tpt-visibility.json
python -m balance.shark_automation_intervals --output /tmp/shark-automations.json
python -m balance.event_jump_benchmark --game-days 28 --output /tmp/synthetic-benchmark.json
python -m balance.structural_scenario_cli balance/examples/automation-layer-prestige-scenario.json --output /tmp/scenario.json
```

명령은 개별 구현 PR의 병합 및 최신 CI 통과 확인 후 실행한다. 원본 VM 새 실행/브라우저 원본 검증은 기존 SHA 고정 GitHub Actions에서 따로 기록한다.
