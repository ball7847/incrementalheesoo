# 2026-12-14 — 성장 설계 CLI ↔ 공식 원본 이벤트 교차 검증 인수인계

## 현재 완료된 연결

**외부 원본을 재현한 기존 마이닝 자체**와 **신규 게임 수치 설계**는 분리해 관리한다.

| 기능 | 코드·증거 | 확정 범위 |
|---|---|---|
| 두 계층 합성 성장 예제 | `balance/examples/two-layer-prestige-economy.json` | ore→cores→crystals→insight의 신규 경제 상태 전이 |
| 실측/모델 시각 비교 | `balance/observations.py` | 동일 *선언* 조건의 이벤트 시간·검열 비교 |
| 증거 무결성 | `--verify-evidence-root` | 실제 파일 바이트 SHA 검사, 원본 게임 동일성 인증 아님 |
| TPT 공식 UI 관측 변환 | `growth-models/tpt_to_balance_observations.py` | 기존 공식 원본 0/10.05/12.05초 및 25초 미도달 기록 |
| Shark 공식 UI 관측 변환 | `growth-models/shark_to_balance_observations.py` | 기존 원본 첫6,387.1, 두 번째8,492.9/12,774.3게임초, M2 |
| 시작 잔고/환생 초기화 분리 | `currencies.<name>.reset_to` | TPT 시작 Points10 vs P 리셋 Points0 |
| TPT 기존 부분 VM/Decimal 대비 | `growth-models/tpt_ui_vm_boundary_contrast.py` | UI 10.05/12.05, 부분 VM 10/12; 50ms 차이 |
| **신규 실제 원본 UI 경계 재실행** | `games/tpt/tpt-original-ui-50ms-boundary-summary.json` | Points는10.00초에10.000000000000007, 캐시9.950000000000006, UI잠김 |
| 선택형 환생 판정 캐시 | `simulation.prestige_gate_mode=source_preproduction_cache` | 초기 TPT P/p11에서 원본 50ms 판정 순서 재현 |
| 개별 구매 유예 | `policy.action_earliest_at` | p11만2초 유예하고 P reset은 매 틱 점검 |

## 새 원본에서 확인한 한 틱 차이의 실증

고정 공식 TPT 소스 `cec9198c8ce9a5c6d107179871cbe84fab92ae0d`의 원본 Vue UI에서 [성공한 실제 Chromium 실행](https://github.com/ball7847/incrementalheesoo/actions/runs/49219799373)을 수행했다.

- `buy-now` 10.00초: 실제 Points `10.000000000000007`, `tmp.p.baseAmount=9.950000000000006`, `tmp.p.requires=10`, `canReset=false`, 리셋 버튼 잠김.
- 10.05초: Points `10.050000000000008`, `tmp.p.baseAmount=10.000000000000007`, `canReset=true`, 버튼 활성.
- `buy-at2`에서는 12.00/12.05초에 **동일한 점수·캐시 전환**이 발생.
- 원본 `js/game.js`의 `updateTemp();gameLoop(diff);fixNaNs()` 순서와 `canReset`의 `tmp[layer].baseAmount >= tmp[layer].requires` 판정이 50ms 캐시 지연을 설명한다. 이 상태 동작이 확인된 범위만 주장한다.

## 명령 및 최신 검증

```sh
python -m unittest discover -s tests -v
python growth-models/tpt_ui_vm_boundary_contrast.py --check
python growth-models/tpt_to_balance_observations.py --policy buy-now --output /tmp/tpt-original.json
python -m balance compare-observations balance/examples/tpt-p11-source-cache-buy-now.json /tmp/tpt-original.json --verify-evidence-root .
python growth-models/shark_to_balance_observations.py --policy buy-p1 --output /tmp/shark-original.json
```

`buy-at2` 원본 정책에서 `manual_interval=2`로 모든 구매와 리셋을 제한하는 것은 잘못된 모델이다. `policy.action_earliest_at={"p11":"2"}`로 **p11 구매만 지연**하고 `priority` 정책의 P 환생 판정은 매50ms 유지한다.

## PR 연속 이력

- #124~#133: 사용자 경제·원본 관측·캐시 원인 탐색 및 원본 UI 계측. 병합 상태는 GitHub를 다시 조회한다.
- [#134](https://github.com/ball7847/incrementalheesoo/pull/134): 캐시 기반 환생 자격 판정 및 구매별 유예. **이 문서 작성 순간의 CI/병합 상태를 현재 결과로 추측하지 않는다.** 최신 HEAD CI 성공 후에만 병합한다.

## 정확하게 남아 있는 한계

1. TPT P/p11의 일부 이벤트 시각과 버튼 상태가 일치하더라도 **원본 전체 플레이/모든 계층/모든 정책의 등가성은 아니다**.
2. 신규 `balance` 경제의 출발 상태와 원본 정책 식별자는 선언 계약이며 원본 브라우저의 실행 증명과 구별한다. 저장/오프라인·UI 지연·다른 업그레이드 효과를 자동 모델링하지 않는다.
3. Shark 두 번째 Prestige는 기존 **M2**, 별도 첫 s2 **한정 E4/M3**와 병합 인증하지 않는다.
4. 원본 6종 전체 게임 인증0, 엄격 자동 밸런싱 적격0, 기존 범위 한정 E4/M3 2구간은 변동 없다.
5. 신규 환생 캐시 옵션은 일반 엔진의 기존 기본 `current_balance`를 바꾸지 않는다. 동일 원본·틱·정책일 때만 결과 비교한다.

## 다음 핵심

- TPT 원본 경계 원인을 검증한 방법으로 공식 **구매 비용/생산 계수/재화 누적 변화의 원본 체크포인트**를 여러 시점 수집하여, 이벤트 시각 일치뿐 아니라 시간 구간별 Points 오차도 독립 검증한다.
- Shark 두 번째 환생은 10Hz 버튼 행동/30fps 원본 루프·누적 Fish 판정을 포함한 하위 경제 규칙을 표현한 뒤 비교한다. 단순히 환생 시각에 맞춰 비용을 임의 조정하지 않는다.
- 설계 도구에서 정책별 재투자·환생 간격·잔액/생산율 간 상충을 모델링하되, 원본 관측과 사용자 목적 함수의 단위를 혼합하지 않는다.
