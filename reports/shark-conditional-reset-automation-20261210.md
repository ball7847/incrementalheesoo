# Shark Incremental 조건부 리셋·자동화 원본 실행 검증 (2026-12-10)

- 고정 실행 기준: `MrRedShark77/shark-incremental@7c4003568bc62e070cb35e612674efce9ee2ef90`
- 공식 원본: [resets.js](https://github.com/MrRedShark77/shark-incremental/blob/7c4003568bc62e070cb35e612674efce9ee2ef90/js/features/resets.js) · [automation.js](https://github.com/MrRedShark77/shark-incremental/blob/7c4003568bc62e070cb35e612674efce9ee2ef90/js/features/automation.js) · [explore.js](https://github.com/MrRedShark77/shark-incremental/blob/7c4003568bc62e070cb35e612674efce9ee2ef90/js/features/explore.js)
- 테스트 환경: 게임 배포 스크립트를 실제 순서로 로드한 Node VM, 배포 SHA-256 확인, 초기 저장 `getPlayerData()`에 조건을 주입. 게임 내 정상 진행으로 획득한 저장 파일은 아니다.
- 실행: `node games/shark/conditional-reset-regression.cjs` 및 `node games/shark/automation-purchase-regression.cjs`.
- 테스트 성공은 GitHub Actions 완료 결과로 확정한다. 실행 전 결과를 성공으로 표시하지 않는다.

## 26개 조건부 리셋 시나리오

| 조건 영역 | 시나리오 수 | 원본에서 검증하는 내용 |
|---|---:|---|
| Core | 6 | 기본 Prestige/Level 초기화, c1 연구 보존, c2 깊이 유지(0·2·4), feature 8 이상에서 5번째 탐험, bestBH 4 이상에서 탐험 기본 생산 |
| Humanoid | 9 | Core 계층 초기화, bestBH 4·진화 목표 1의 건물 보존, 목표 4의 연구 보존, 목표 3의 탐험 깊이 |
| Solar Observ/Reserv | 2 | `reserv.doReset`과 `traject.doReset`의 재화·업그레이드 연쇄 |
| Black Hole | 4 | bestBH 0·3·4·7별 reset 횟수, feature, humanoid shark, 자동화, 진화 보상 |
| 요구 조건 | 5 | 누적 Prestige와 현재 Fish 구분, 난이도별 태양계 리셋, 입자 가속기 합계 임계 6 |
| 합계 | **26** | 개별 격리 상태; 장기 플레이 경로와는 구분 |

### 검증 중 발견: 진화 목표 3의 깊이 복구는 Core 리셋에서 다시 소멸

Humanoid `doReset`은 목표 3이 있으면 탐험 5종의 깊이를 각 최대값으로 만든다. **그러나 바로 다음에 `RESETS.core.doReset()`을 호출**하므로, 기본 연구 c2=0에서는 탐험 0~3 깊이가 0으로 재초기화되고 4번(Kelp) 깊이 7,290만 남는다. 최초 테스트는 5종 모두 보존될 것으로 기대해 실패했으며, 실제 호출 순서를 반영하여 수정 후 재검증한다.

이것은 게임을 설계할 때 개별 리셋 보너스의 효과만으로 최종 보존 상태를 판단하면 잘못된 결과를 얻는 사례다. 설계 지식베이스에서 순서 의존 리셋(ordered cascaded reset)로 분류한다.

## 10개 자동화 구매 검사

| 구분 | 시나리오 수 | 의미 |
|---|---:|---|
| Shark 자동화 | 7 | 초기 미해금, 토글 해금, 구매 문턱, 최소 구매, 최종 단계 비용 차감, 토글 반복 |
| Shark Upgrade 자동화 | 1 | `su`의 일괄 가격 차감 |
| Prestige Upgrade 자동화 | 2 | `spu`의 Ice 깊이 100 해금 및 구매 |
| 합계 | **10** | 자동화의 실제 업그레이드/지급 경로 일부 |

`AUTOMATION.shark` 초기 비용 1,000 Prestige Shards, 단계별 가격 `1000×3^l`, `AUTOMATION.su`는 `1000×2^l`. 자동화는 `buyAutomation` 함수 안에서 가격과 bulk를 판단하고, 타겟 최종 단계 비용만 차감한다. `x.max`는 타이머 간격이 `1/FPS`까지 감소하는 레벨로 계산한다.

이 구매 규칙은 자동화 장비를 개발할 때 단순한 가격 기하급수열만으로 초반 경제 소모량을 추정해서는 안 된다는 근거다.

## 제한

- BH 컷신, Hadron 컷신, REBIRTH, Omni 후기, 실제 플레이 시간을 통한 재현은 범위 밖.
- 테스트에는 직접 함수 호출이 포함된다. UI 접근 경로의 모든 해금 조건과 동일하다고 표시하지 않는다.
- 실제 게임 로그와 장기 시뮬레이션을 획득한 것이 아니다.
- 누적 정규화 레코드 2,551개, 수식 47개, `numeric_simulation_ready` 판정은 변경하지 않았다.

추가 교차 검증: 목표3 + Core 연구 c2가 1·2·3·4인 경우 최종 남는 탐험 깊이 수가 차례로 2·3·4·5개(항상 Kelp 포함)로 달라지는 조건을 검증한다. 이는 독립 시뮬레이터에서 리셋을 함수 순서대로 실행해야 하는 직접적 근거다.

## 자동화 23종 전체 비용·간격 표본

고정 원본 런타임에서 `AUTOMATION` 전체 23종의 ID, 비용 통화, 초기 비용, 첫 단계 시간 배율, 최종 자동화 최대 레벨 및 30FPS 기반 최소 간격을 관측했다. [23개 고정 표본](../games/shark/automation-interval-samples.json) · `node games/shark/automation-interval-probe.cjs --check`. 전체 23종의 초기 저장에서는 자동화 해금 플래그가 모두 false다. 최대 레벨은 16·33·55 세 종류이며 각 레벨 상한의 실질 작동 간격은 1/30초다. 이 표본은 구매 실행·중후반 실제 해금·자동 트리거 작동률까지 검증하지는 않는다.
