# Shark Incremental 원본 VM 120초 투자·Prestige 게이트 연속 실행 (2026-12-11)

## 실험 정의·근거

- 공식 Shark Incremental 원본 커밋: [`7c4003568bc62e070cb35e612674efce9ee2ef90`](https://github.com/MrRedShark77/shark-incremental/tree/7c4003568bc62e070cb35e612674efce9ee2ef90).
- 기존 42초 실험 [원본 관측](../games/shark/early-s1-extended-samples.json)과 최초 42초의 구매 시각, 레벨, 업그레이드·Fish 잔액을 대조.
- 신규 [실행 코드](../games/shark/prestige-continuation-120s-probe.cjs), [고정 120초 JSON](../games/shark/prestige-continuation-120s-samples.json).
- 신선한 `getPlayerData()`에서 고정 원본 `updateTemp`, `calc(1/FPS)`, `upgradeShark(false)`, `canAffordSharkUpgrade`, `buySharkUpgrade('s1')`, `RESETS.prestige.require`를 실행. Prestige 조건 충족 시에만 `RESETS.prestige.reset(false)` 호출하도록 구성.
- 실험 시간 **120초, 30FPS**, 1틱당 레벨 구매 1회와 정책별 s1 구매 1회 기회. 플레이어 조작 지연은 없음. 동일 시작 상태 및 시계.
- 근거 **E2 부분 원본 VM**, 성장 모델 **M2**. 브라우저 원본 전체 플레이·독립 참조 대조(E4/M3)가 아니고 자동 밸런스 투입 부적합.

## 원본 실행 결과

| 정책 | 첫 Lv.4 | 첫 Lv.5 | s1 구매 총수 | 종료 Fish 잔액 | 종료 Fish/s | 120초 누적 Fish |
|---|---:|---:|---:|---:|---:|---:|
| 레벨만 구매 | 59.2333초 | 미도달 | 0회 | 3,889.1333 | 64 | 4,999.1333 |
| s1 첫 1회 구매 | 42.5667초 | 미도달 | 1회 | 9,911.5333 | 128 | 11,121.5333 |
| s1 구매 가능 시 반복 | 53.4667초 | **93.4667초** | 61회 | 12,445.9965 | 9,920 | 357,485.8 |
| 반복 + 첫 Prestige에서 즉시 리셋 | 53.4667초 | **93.4667초** | 61회 | 12,445.9965 | 9,920 | 357,485.8 |

모든 정책에서 최초 Shark Lv.3는 **17.5666667초**, 최초 s1 구매가 있는 정책에서는 **21.7333333초**였다. 장기 반복 투자 정책은 초반 Lv.4 구매 시점이 s1 1회 구매보다 **10.9초 느렸지만**, 120초 내 유일하게 Lv.5에 도달했다. 이 목표의 `null`은 120초라는 관측 구간에서 미도달했다는 뜻이며 무한대·전략 부재·전역 실패가 아니다.

**출발 조건이 같은 정책 간 비교:**
- s1 1회 구매 vs 레벨만: 종료 Fish 잔액 +6,022.4(9,911.5333−3,889.1333), Fish/s 2배(128/64).
- s1 반복 vs s1 1회: 종료 Fish 잔액 +2,534.4632(12,445.9965−9,911.5333), Fish/s 77.5배(9,920/128). 다만 61회 구매 정책은 조작 예산이 다르므로 자동화 혜택이나 동일 노동량 효율이라는 해석은 금지.
- s1 반복 vs 레벨만: 종료 Fish/s 약 155배(9,920/64), 누적 Fish 약 71.51배(357,485.8/4,999.1333). 누적 Fish에는 소비된 Fish도 포함되며 현재 잔액과 다르다.

## Prestige 결과와 검증 공백

고정된 공식 소스의 최초 Prestige 해금은 **누적 Fish 최소 1e36**이다. 120초의 네 정책에서 해금 시각·최초 리셋 시각은 모두 `null`, 실행 횟수는 모두 0이었다. 따라서 마지막 두 반복 정책의 결과가 같은 것은 리셋 규칙의 우열이 아니라 **실험 중 리셋 조건이 성립하지 않았기 때문**이다.

실제 Prestige 이후의 생태·회복·Core 진입은 아직 검증되지 않았다. 해당 목적에는 추가 구매 정책(특히 연구·후기 Shark 강화), 원본 해금 경로 및 더 긴 실행을 검증할 필요가 있다.

## 실행 비용과 재현

처음 시도한 240초×5정책 원본 VM 실험은 한 정책 호출에서 Node VM의 **210,000ms** 실행 제한으로 실패했다. 오류를 성장 정체나 게임의 설계 문제로 해석하지 않았다. 120초×4정책으로 범위를 조정하고 원본의 42초 결과 교차검사를 유지한 뒤 CI에서 성공했다.

재검증:
```sh
node games/shark/prestige-continuation-120s-probe.cjs --check
node --expose-internals growth-models/build_registry.cjs --check
python growth-models/compare_policies.py --check
python -m unittest discover -s tests -v
```

실행 상태가 바뀌거나 비용이 달라지면 고정 SHA와 시뮬레이터 의사결정 순서를 먼저 감사한다. 다음 작업은 이 120초 시점과 이어지는 성장 구간을 **중간 체크포인트 기반 부분 구간으로 분할**하고, 보조 연구/업그레이드의 원본 해금·비용을 연결해 첫 Prestige 목표를 실제로 도달할 수 있는지 검증하는 것이다.

기존 [Shark 원본 분석](../games/shark/README.md), [성장 모델 등록](../growth-models/segment-registry.json), [정책 비교](../growth-models/policy-comparisons.json) 참조.
