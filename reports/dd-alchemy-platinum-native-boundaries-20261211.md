# DodecaDragons Alchemy / Platinum 원본 경계 관측 (2026-12-11)

## 원본·실행 범위

공식 DD `scripts/break_eternity.js`, `scripts/constants.js`, `scripts/alchemy.js` SHA-256을 확인한 고정 버전에서 `unlockAlchemy()`, `platinumConvert()`, `buyPlatinumUpgrade(1..9)`를 직접 호출했다.

- [원본 43건 실행기](../games/dd/alchemy-platinum-native-boundaries-probe.cjs), [고정 결과 JSON](../games/dd/alchemy-platinum-native-boundaries-samples.json), [전용 CI](../.github/workflows/dd-alchemy-platinum.yml).
- 최초 [GitHub CI #48791108856](https://github.com/ball7847/incrementalheesoo/actions/runs/48791108856) 성공 후, 관측 JSON을 재계산 검사 `--check`의 기준으로 동결했다. 해당 후속 커밋의 CI 결과는 별도로 확인해야 한다.
- 시작 상태의 Gold·Platinum·강화 레벨·전환 대기시간은 주입했다. UI는 DOM 스텁이다. 정상 게임 시작부터 Alchemy에 도달하는 시간, 자동화와 저장·오프라인, 원본 Platinum 생산량은 미검증.

## 관측 결과

| 원본 호출 | 입력 상태 | 관측한 결과 |
|---|---|---|
| `unlockAlchemy()` | Gold 19,999,999 | 해금 2 유지, Gold 미차감 |
| `unlockAlchemy()` | Gold 20,000,000 | 해금 2→3, Gold 0 |
| `unlockAlchemy()` | Gold 40,000,000 | 해금 2→3, Gold 20,000,000 |
| `platinumConvert()` | cooldown0, 예정 Platinum10, 기존 Platinum2, Gold999 | Platinum12, Gold0, cooldown3 |
| `platinumConvert()` | cooldown1 | 재화 변화 없음 |
| `platinumConvert()` | 예정 Platinum0 | 재화 변화 없음 |
| `platinumConvert()` | 예정 Platinum12,345 | Platinum12,347, Gold0, cooldown3 |

Platinum 강화 9종 × 아래·같음·위·레벨 상한 4종 = 36개 원본 구매 실행도 완료했다. 동결 JSON은 가격, 잔액, 강화 전후 레벨, Miner 관련 부수효과를 항목별로 기록한다. 가격 아래·상한 상태에서는 구매하지 않았고, 가격 이상·상한 미만에서는 구매가 실행됐다. 새 구매 가격은 검증된 조건부 원본 값만 사용한다.

## 성장 설계 판단

Alchemy 진입의 **Gold 20,000,000 소비 해금**과 Platinum 변환의 **현재 Gold 전액 소비 + 쿨다운3**을 분리해야 한다. 구매는 보유 요구와 직접 차감을 별도로 다뤄야 한다. 이 표본은 E2 원본 함수 격리·일부 전이 확인이며, 시작을 주입했으므로 정상 플레이 시간이나 M3/자동 밸런스의 근거가 아니다. 다음은 Gold→Alchemy 정상 해금·Platinum 생산→전환→재투자까지 원본 시간축을 연결하는 것.

## Platinum 강화 9종의 관측 시작 가격/상한

| 강화 번호 | 최초 가격(Platinum) | 원본 레벨 상한 | 가격 정확히 보유 시 |
|---:|---:|---:|---|
| 1 | 200 | 20 | 1레벨 구매, 잔액0 |
| 2 | 500 | 20 | 1레벨 구매, 잔액0 |
| 3 | 750 | 1 | 1레벨 구매, 잔액0 |
| 4 | 1,500 | 5 | 1레벨 구매, 잔액0, Miner 비용64→59 |
| 5 | 2,000 | 1 | 1레벨 구매, 잔액0 |
| 6 | 15,000 | 4 | 1레벨 구매, 잔액0 |
| 7 | 1,000,000 | 20 | 1레벨 구매, 잔액0 |
| 8 | 1e22 | 5 | 1레벨 구매, 잔액0 |
| 9 | 1e30 | 5 | 1레벨 구매, 잔액0 |

모든 강화는 주입된 **레벨 0에서 1회만 구매**한 결과다. 레벨 2 이후 비용 곡선이나 전체 마스터 상한의 정상 도달을 설명하는 표가 아니다. 36개의 below/equal/above/cap 경계 시나리오만 확정한다.
