# 게임 간 비교

## 현재 비교 기준 (2026-12-11 이후)

서로 다른 게임의 초반 실험 시간을 동일한 ‘게임 속도’ 순위로 환산하지 않는다. 원본 도달 상태·원본 실제 함수/모사 함수의 구분·동일 목표 이벤트/시간·행동 예산·동일 지표가 확보된 경우에만 [공통 지표 계약](metric-contracts.md)에 따라 비교한다. [성장 모델 중심 운영 가이드](../docs/growth-model-first-mining.md)와 [구간 템플릿](../growth-models/SEGMENT-TEMPLATE.md)을 모든 신규 비교 작업에 적용한다.

---


조사 버전은 [출처 인덱스](../sources/README.md)에 고정했다. 성장 실험은 초기 상태·정책·시간 단위가 서로 달라 절대 시간을 한 순위로 묶을 수 없다.

| 게임 | 초기 생산과 소비 | 주요 진행 제어 | 비교 시 고려할 조건 |
|---|---|---|---|
| Calculator Evolution | 프로세스 교대로 Number·Money 생산 | Reboot·Quantum·Singularity·Infinity, 복수 재화, 격자·도전 | 수동 전환 횟수, CPU와 Base 업그레이드 비용 경쟁 |
| Prestige Tree Rewritten | points로 계층과 업그레이드 구매 | 계층별 gain과 reset, 유지 예외 및 역방향 요구량 | 정적·일반 계층의 요구 곡선, 리셋 정책 |
| DodecaDragons | Gold·Dragon·Fire 및 후속 재화 효과 연쇄 | Alchemy·Magic·Sigils·Essence 등 단계별 해금 | 중앙 스크립트와 기능별 스케줄, 배포 변경 |
| Shark Incremental | Shark와 연구, 해금 단계별 자원 | Core·Evolution·Singularity·Hadron·Omni·Rebirth | 자동화 순서, 스케일링, 저장 이전 |
| Incremental Mass Rewritten | Mass·Ranks·건물과 계층별 재화 | Atom·Supernova·Quantum·Darkness·Infinity | 중첩 softcap·overflow 및 임시 상태 |
| Antimatter Dimensions | 상위 Dimension이 하위 Dimension을 생산 | Infinity·Eternity·Reality, 연구, Glyph와 Celestials | 다단 생산의 시간 의존성, 지속 보너스와 시간 가속 |

부분 모델에서 동일 게임 안의 전략을 비교한 예로, CE 초기 수동 정책에서 첫 CPU가 129.822초에 구매 가능했다. 그때 즉시 사면 첫 Base 업그레이드의 구매 가능 시각은 136.983초였고 CPU를 사지 않으면 134.574초였다. TPT의 초기 리셋 실험은 즉시 전략이 0/10초, 시작을 늦춘 전략이 5/15초였다. DD의 Miner 세 번째 구매는 기본 실험 39초에서 비용 및 성장 비용의 결합 변경 시 46초였다. 각 결과는 지정 정책을 적용한 시뮬레이션이다.

Prestige Tree Classic 1.2는 별도 버전으로 등록했다. Classic의 중앙 `LAYER_DATA`와 공통 리셋·역산 함수에서는 기본 계층 속성과 공통 수치 변환을 따로 추출할 수 있다. Rewritten에서는 계층별 콜백과 엔진 경계를 함께 추적해야 한다. [Classic 근거 및 초기 실행 시험](../games/tpt/classic-1.2/README.md)

[6종 초기 구간 민감도](early-sensitivity.json)는 서로 다른 정책의 1~2개 초반 이벤트에 한정된다. `node --expose-internals comparisons/early_sensitivity.cjs`로 재현한다. TPT에서는 초기 요구량을 10에서 11로 올리자 기본 10 Points와 생산 해금의 상호 의존 때문에 첫 리셋에 도달할 수 없었다. DD는 비용 상수 +10%와 비용 성장 밑 +10% 각각, 그리고 결합 조건을 비교했다. IMR과 Shark는 원본 기본 궤적을 1틱 이내로 근사하는 초기 단일 생산 구간에서 비용·생산 변화를 비교했다.

## 공통 지표로 비교 가능한 기존 실험을 처음 정규화함 (2026-12-11)

[6게임 성장 구간 12개, 정책 65개](../growth-models/segment-registry.json) · [동일 구간 비교 29쌍](../growth-models/policy-comparisons.json) · [해설·근거](../reports/growth-segment-portfolio-20261211.md). 목표 의미·시뮬레이션 시작점이 다른 게임 간 **절대 도달 시간의 우열**은 계산하지 않는다. 미도달 정책에는 null과 이유를 사용한다.

## DD 추가 Fire 투자: 동일 시작 상태에서 목표에 따른 우열 변화 (2026-12-11)

[원본 Fire2·4·5 14개 제한 연속 경로](../reports/dd-post-adult-fire-investment-14400s-20261211.md) 중 Fire1 미구매 상태의 Fire2+4는 Gold2천만을 116초에, Fire2+4+5는 147초에 달성했다. 그러나 Gold10억 시각은 5671초 대 2766.5초로 역전된다. 비교 지표는 **동일 이벤트/동일 시작 상태** 내에서만 계산하며 추가 4시간 내 미도달 Stage3·Alchemy 실제 해금은 측정된 도달 시각으로 대체하지 않는다.

## CE CPU 먼저 투자 vs Base를 위해 저축 (2026-12-11)

[동일한 원본 시작 상태·33ms 정책의 CPU/Base 첫 구매](../reports/ce-cpu-base-purchase-order-240s-20261211.md)에서 양쪽 목표 도달은 CPU 우선 136.983초, Base 우선 144.111초. 양쪽 확보 시간이 **7.128초 차이**였지만 Base 자체는 저축 정책이 2.409초 빠르게 확보한다. 이처럼 각 기기의 최초 획득 시간·복합 목표 완성 시간·해당 시각의 Money 잔액을 각각 분석한다.
