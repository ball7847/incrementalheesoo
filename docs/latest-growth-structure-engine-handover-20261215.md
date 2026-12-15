# 2026-12-15 전구조 설계·원본 자동화 6게임 비교·장기 검증 인수인계

> 최신 작업 안내. PR 상태와 main SHA는 반드시 GitHub에서 다시 확인. 완료로 확정된 기능, PR 심사 중 구현, 실제 원본 동등성을 구분한다. 증분형게임 마이닝의 목표는 전체 성장구조 설계이며 원본 구매시각 전수 재생이 아니다.

## 원본과 합성 도구의 범위

원본 6게임 CE/TPT/DD/Shark/IMR/AD는 read-only SHA 고정 근거. PR #216(Calculator Evolution Quantum/Auto_Upgrader), #220(IMR Rank 및 Building), #221(DD Magic retention), #222(AD Autobuyer)에서 대표 직접 원본 검증. TPT 자동화는 #229의 *unreviewed* 상태이며 미존재 판정이 아니다. #229가 미병합이면 이 비교표는 해당 브랜치에만 있다. DD 일부 원본 파일 배포 해시 CONFLICT는 그대로 유지한다.

- CE: Quantum 51~57 보유·toggle과 tickDone 위상, Qubit 용량(차감 아님), 원본 호출 순서. 실제 Reboot 등의 후속 호출이 이후 해금 플래그를 바꿀 수 있음.
- Shark: calc(dt) 누적, off 시 타이머 초기화, 주기 초과 시 호출당 trigger 1회; 합성 activation_interval이나 구매비용은 원본과 동일하지 않음.
- IMR: calc 내부 자동 Rank bulk와 Buildings.tick의 해금·토글·조건부 last-tier 차감. 호출 주기와 reset/Challenge 예외의 기계적 복제 금지.
- DD: Magic 리셋 성취 보존 3개 trigger 경계, Miner 자동 구매/Platinum maxAll의 상이한 게이트. 원본 전체 스케줄 미검증.
- AD: recorded realTimePlayed(ms) 간격 시계, 0.6 강화 및 최소 100ms 기본간격, Infinity modifier, Eternity retention/시계 재시작. 범용 게임초 시계로 정확 변환 불가.
- TPT: 이 비교의 자동화 발동 시계는 미검토. 기존 원본 TPT 레이어·환생 실증 범위와 구분.

## 구현 PR 지도

| PR | 기능 | 출처/실행 및 한계 |
|---|---|---|
| #215 | A 기존 변경/B 신규 추가/C 혼합의 다정책·다목표·Pareto·요소 제거 실험 | `balance.structural_design_portfolio`; 합성 |
| #216 | CE 원본 Quantum tick 위상·실구매/리셋 일부 | `games/ce/quantum-automation-dispatch-probe.cjs` |
| #217 | 조건 기반 자동 환생·쿨다운/상한 및 이벤트 점프 경계 | `balance.automation_lifecycle_runtime`; 합성 |
| #218 | 구조 템플릿 후보의 유한 Cartesian grid | `balance.structural_candidate_grid`; 합성 |
| #219 | 자동 환생 간격/목표와 설계 후보의 통합 | `balance/examples/automatic-reset-design-grid.json` |
| #220 | IMR Rank·Buildings 원본 주입 상태 | `games/imr/auto-rank-building-probe.cjs` |
| #221 | DD Magic reset Achievements 보존 경계 | `games/dd/magic-reset-retention-probe.cjs` |
| #222 | AD Autobuyer 원본 class clock/interval | `games/ad/autobuyer-clock-probe.cjs` |
| #223 | 유료/무료 획득과 activation interval/tick phase | `balance.structural_lifecycle`; 합성 |
| #224 | batch_limit, spending=sum/last/none | `balance.automation_lifecycle_runtime`; 합성 |
| #225 | 속도 강화 구매·간격 배율/하한·환생 보존 | `docs/automation-speed-upgrade.md`; 합성. CI/병합 상태 재확인 |
| #226 | 후보별 speed upgrade 시각과 정책 목표 연결 | `docs/automatic-speed-design-grid.md`; 합성. CI/병합 상태 재확인 |
| #227 | 대표 prefix 고정/가속 진행 이벤트 동일성 자동검사 | `docs/structural-prefix-parity.md`; 합성. CI/병합 상태 재확인 |
| #228 | 몇 개의 대표 speed 구매시점·미구매 선택지 Pareto | `docs/automation-speed-policy-search.md`; 합성. CI/병합 상태 재확인 |
| #229 | 6게임 원본 자동화 패턴 출처 SHA·매핑 장애 | `docs/source-automation-archetypes.md`; 근거에 기반한 메타 카탈로그. CI/병합 상태 재확인 |

**병합 방법:** #225와 #226, #228은 선행 코드의 Git 이력을 보존하도록 각각 최신 기준 조상과 병합(commit ancestry)했다. 반드시 #225 → #226 → #228 순서로, HEAD의 전체 CI 성공 후 `merge` 방식으로 병합해야 squash 후 충돌을 반복하지 않는다. #227/#229는 독립 기능으로 main 업데이트 후 필요 시 충돌 재검토. PR 생성 자체는 구현 완료/원본 인증이 아니다.

## 실제 실행

```sh
python -m unittest discover -s tests -v
python -m balance.structural_candidate_grid balance/examples/structural-candidate-grid.json --output /tmp/design.json
python -m balance.structural_candidate_grid balance/examples/automatic-reset-design-grid.json --output /tmp/reset-grid.json
python -m balance.structural_candidate_grid balance/examples/automatic-speed-design-grid.json --output /tmp/speed-grid.json
python -m balance.automation_speed_policy_search balance/examples/automation-speed-policy-search.json --output /tmp/schedule.json
python -m balance.structural_parity_audit balance/examples/structural-prefix-parity.json --output /tmp/parity.json
python -m balance.source_automation_archetypes --output /tmp/patterns.json
```

위 마지막 네 명령의 모듈은 해당 PR이 main에 병합되기 전에는 해당 브랜치에서 실행한다. source-pinned JS 검증은 `tools/fetch_evidence.py`에서 원본 파일 SHA 검증 후 각 `.github/workflows`의 매트릭스를 사용한다. 실제 원본 source 모듈이나 게임 에셋을 이 저장소에 복사하지 않는다.

## 엄격한 미완료 조건

- 6게임의 full-game 원본 계산 패리티, 전수 상태 전이, 장기 구매 시간 검증 미달. 인증 E4/M3 원본 *범위 제한* 성장구간 2개, 전체 게임 0, 엄격 자동 밸런스 적격 0 유지.
- 자동 속도 강화/무료 획득/배치/위상은 **사용자가 정의한 합성 설계 규칙**. 게임별 원본의 Qubit, realTime, reset 유지, 계산 1회 제한, bulk inverse를 일반화하지 못한다.
- 유한 후보 12개 등 탐색 경계가 있다. 추천은 시험된 후보 내에서만; 입력에 없는 임의 게임 룰을 생성하지 않는다. 미승인 신규 콘텐츠의 게임 적용 금지.
- 플레이어 Shark 1회차 엔딩 현실 28일은 비최적 체감 경과; 게임초/능동 조작초/오프라인 보상/목표 최적시간으로 간주하지 않는다.
- 장기 28 *가상 게임일* 테스트는 빠른 엔진만 계산한 synthetic 재현이다. 대표 구간 fixed parity 확인을 전체 28일 고정틱 증명으로 승격하지 않는다.

## 다음 개발의 정확한 선행 순서

1. #225~#229 중 현재 HEAD에서 전체 10개 필수 CI 완료된 PR만 순서대로 병합. merge 충돌·테스트 실패는 재실행 로그로 수정. branch HEAD와 main SHA 인수인계.
2. 신규 자동화의 시간 기반 속도 강화를 **원본이 명확히 같은 시계 축으로 선언된 경우에만** source-backed partial 모델과 연결. CE tick 위상, AD 현실 ms, Shark calc(dt) 1회 제한, IMR per-calc는 각각 직접 실행 경계로 유지.
3. 3~5 레이어·자동 환생·유료 레이어·마일스톤·자동화 속도 강화 통합 시나리오에 다중 정책/ablation/장기 체크포인트 추가. 가격/보존/조건을 user-approved 값과 candidate 값으로 명확히 구분.
4. 모든 성장 구간의 시간 축과 정책 출처·게임 버전·수치 엔진/정밀도 주석, 오류 발생 시 fallback, 원본 짧은 대표 구간 대조를 유지. 장기 real-world 완료일은 explicit `account_clock_sessions`/offline 정책 선언이 있을 때만 추정.
5. UI에서 게임 기획 입력 → 기존/신규/혼합 후보 → 선정/실패 이유 → 정책별 레이어·환생·마일스톤·자동화 영향·콘텐츠 제거 실험 → provenance 검토까지 연결. 승인 전 게임 적용 금지.
