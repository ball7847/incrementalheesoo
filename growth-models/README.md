# 성장 모델 자료 운영

## 최신 원본 정상 경로 인증 인덱스 (2026-12-14)

**현재 범위 제한 E4/M3 인증 성장 구간은 정확히 2개**다. [Shark 새 게임→첫 s2](shark-first-s2-m3-evidence.json)와 [Prestige Tree Rewritten 공식 고정 GitHub 원본 첫 P→p11→두 번째 P](tpt-scoped-two-prestige-m3-evidence.json)이다. [검증 구간 전용 DB](verified-m3-segments.json)는 원본 증거에서 자동 재계산되고 `python growth-models/verified_m3_catalog.py --check`로 확인한다. 별도 [인증 검토 보고서](../reports/scoped-verified-m3-portfolio-20261214.md)에 실제 원본 해시와 한계를 명시했다.

TPT 공식 GitHub 고정 버전은 14개 첫 페이지 자산 중 공개 배포 `index.html`과 1개 SHA 불일치가 있으므로 공개 배포 화면까지 인증한 것은 아니다. [실제 원본 저장/페이지 새로고침/복귀](../reports/tpt-native-save-reload-second-prestige-20261214.md)는 **오프라인 보상 기능을 끈 뒤** 5초 저장→10.05초 두 번째 Prestige를 검증한 동일 구간 후속이며, 별도의 신규 M3 구간으로 중복 집계하지 않는다.

아래 문서의 6게임·14 레거시 성장 구간·72정책·34쌍은 기존 **제한적 부분 모델**의 관리 통계이고 E4/M3 2개와 동일한 집계가 아니다. 게임 전체 인증도 아니며, `tools/design_readiness_audit.py`의 엄격 자동 밸런싱 적격은 **0개**다.

[신규 마이닝 운영 기준](../docs/growth-model-first-mining.md) · [구간 작업 템플릿](SEGMENT-TEMPLATE.md) · [공통 지표 계약](../comparisons/metric-contracts.md)

## 역할

이 폴더는 *검증된 원본 게임의 연속 성장 구간*을 대상으로 시작 상태→입력 정책→상태 전이→목표 이벤트→수치 지표를 연결하는 작업 영역이다. 기존 `games/<game>/`의 원본 함수 코드·고정 JSON·정규화 인벤토리는 계속 사용한다. **여기에 보고서가 존재한다고 해당 게임이 전체 재현되거나 자동 밸런스 준비가 됐다는 뜻은 아니다.**

## 구간 기록 규칙

1. 게임·버전/배포 해시, 기준선과 목표 이벤트를 먼저 정의한다.
2. `SEGMENT-TEMPLATE.md`를 복사하여 게임별 폴더에 저장한다. 마이닝된 사실과 계획을 구분한다.
3. M2는 부분 생산식/원본 함수/주입 정책 연결이 가능하다는 의미다. 정상 게임에서의 도달 시간으로 표기하지 않는다.
4. M3는 실제 정상 경로·원본 참조 대조가 추가돼야 가능하다. 리셋/저장·오프라인 효과가 미포함인 경우 검증 범위를 반드시 줄여 표시한다.
5. 서로 다른 게임의 원시 생산량이나 통화 단위는 직접 비교하지 않는다. 공통 지표의 정의·목적·조건이 같을 때만 비교한다.

## 2026-12-11 시작 시점의 기존 자산

| 자료 | 잠정 구간 수준 | 검증 범위 |
|---|---|---|
| [DD Gold·Fire·Dragon 초기 30분](../reports/dd-gold-fire-dragon-1800s-20261211.md) | M2 (제한적) | 8개 고정 행동 정책, 480 체크포인트, 일부 초기 원본 생산식과 구매/해금 함수 |
| [DD Adult Dragon 저축 4시간](../reports/dd-adult-dragon-savings-14400s-20261211.md) | M2 (제한적) | 4개 고정 저축 정책, 480 체크포인트, Stage2 도달 및 Fire×100 |
| [TPT 28개 리셋 콜백](../reports/tpt-remaining-reset-runtime-20261211.md) | M1~M2 재평가 필요 | 2,606개의 격리 호출, 실제 전체 rowReset/연속 성장 불포함 |
| CE/Shark/IMR/AD 기존 성장 실험 | 재평가 필요 | 각 게임 README와 진행표의 범위 제한 확인 |

위 M 값은 **전환 계획상 잠정 분류**다. 모든 새 등록과 수준 승격은 실제 해당 구간의 충족 증거를 검토해야 한다. 기존 정규화 및 자동 밸런싱 적합 판정을 변경하지 않는다.

## 최초 6게임 데이터 기반 성장 구간 등록 (2026-12-11)

- [기계 판독 구간 레지스트리](segment-registry.json): **6개 게임, 12개 구간, 65개 실험 정책**, 목표 시간 기록 48개·미도달/미관측 17개. E/M은 기존 근거 범위 내에 보수적으로 분류한다.
- [동일 구간 정책 비교](policy-comparisons.json): **29쌍**, 양쪽 도달 20쌍·비교 불가 9쌍. [재계산](compare_policies.py) · [전체 평가 보고서](../reports/growth-segment-portfolio-20261211.md).
- 생성/재현: `node --expose-internals growth-models/build_registry.cjs --check`(TPT 원본 Decimal 캐시 필요)와 `python growth-models/compare_policies.py --check`; Python/Node CI에 연결한다.
- **중요:** 이들은 **기존 실험의 표준화**, 정상 플레이 재생 또는 독립 실행 모델 정확성 인증이 아니다. 모두 M2 이하로 기록하고 자동 밸런싱 투입 플래그는 끈 상태를 유지한다.

## 원본 E3 부분 통합 증거: TPT 리셋 후 상태 (2026-12-11)

[TPT 초기 8개 계층에서 실제 rowReset+layerDataReset 통합 상태](../reports/tpt-early-integrated-rowreset-20261211.md) 24개를 추가했다. 이는 **일부 원본 함수가 결합된 E3 부분 증거**로서, 원본 시간을 계산하는 M3 성장 구간과 구별한다. 기존 TPT 축소 초기 모델 `tpt-prestige-two-15s`의 수준은 **M2 유지**.

## TPT 최초 Prestige 요구·보상 원본 경계 (2026-12-11)

[원본 P 획득 공식·실제 리셋 분기 11개 상태](../reports/tpt-first-prestige-native-boundaries-20261211.md). Points10→P1, 40→P2, 90→P3. 이는 기존 TPT 15초 축소 성장 모델이 사용한 프레스티지 보상의 **기본 원본 경계 근거**를 확대하지만, 생산·구매·정상 플레이 도달 시간은 여전히 검증되지 않았으므로 M2를 유지한다.

## Shark 원본 실행 구간 확대 (2026-12-11)

[42초 원본 VM에서 s1 구매 0·1·18회 정책](../reports/shark-s1-investment-42s-20261211.md)을 추가해 **생산량과 잔고의 정책별 시간차**를 검증했다. 1회 s1 구매는 21.7333초, 기준선 Fish 잔액 첫 역전은 25.9333초다. 초당 생산 배율과 재화 잔고를 혼동하지 않고 비교한다. 이번 원본 구간을 최신 레지스트리의 **8번째 구간**으로 등록해 당시 전체가 8구간·36정책이 됐으며, 전체 Prestige/Core 종단은 미검증이다.

## TPT 최초 P→p11 구매→다음 P 연속 전이 (2026-12-11)

[5개 25초 정책의 원본 성장·업그레이드·리셋 함수 통합](../reports/tpt-p11-two-prestige-cycle-20261211.md): 배포 초기값 Points10→즉시 Prestige1→p11 비용 P1→기본 Points/s1→두 번째 Prestige 10초. p11 2/5초 지연이면 12/15초, 미구매는 25초 내 미도달. **가상 0.5초 틱·단순 해금/다른 계층 스파이**를 포함하므로 독립 원본 정상 실행 대조 전 M2 제한.

## IMR 실제 원본 초기 투자 구간 90초로 확대 (2026-12-11)

[Rank와 Muscler 0/1/3회 구매 정책 5개](../reports/imr-rank-muscler-90s-20261211.md)를 고정된 원본 VM에서 90초까지 검증했다. Rank-only 대비 Muscler1회는 25.10초, 3회는 38.45초에 같은 시각의 Mass 잔액을 회복했다. 이는 **경제 전체 투자회수나 다음 Rank 실측이 아닌 M2의 제한적 잔액 비교**이며 8개 구간/36정책 레지스트리에 추가 등록하기 전까지 별도 실험으로 기록한다.

## DD Adult Dragon Stage2 이후 투자 구간 신규 등록 (2026-12-11)

[2개 이전 제한 상태 × 7개 Fire2/4/5 정책 = 14개 원본 함수 성장 경로](../reports/dd-post-adult-fire-investment-14400s-20261211.md). 총 1,680개 체크포인트, Gold2천만 도달 10정책, 4정책 미도달, 14개 전부 Stage3 Gold1조 미도달. **공통 레지스트리 최신 6게임·11구간·60정책, 목표 도달 시각 46개/미관측 14개**. 동일 구간 정책 비교 25쌍 가운데 19쌍은 양쪽 도달, 6쌍은 한쪽 이상 미도달. 모든 신규 정책은 M2이며 원본 독립 실행 검증·자동 밸런스 준비로 승격하지 않았다.

## Calculator Evolution CPU/Base 구매 우선순위 (2026-12-11)

[원본 CE 240초 5정책](../reports/ce-cpu-base-purchase-order-240s-20261211.md)에서 **source 초기 상태**로 CPU와 Base 각각 1개를 처음 사는 목표를 설정했다. CPU 선구매 136.983초·Base 선저축 144.111초(7.128초 차이), CPU만/Base만/미구매는 복합 목표 미도달 3건. 현재 통합 레지스트리는 **6게임·12구간·65정책**(목표시각48, 미관측17), [동일 구간 비교 29쌍](policy-comparisons.json) 중 양쪽 도달20쌍·한쪽 이상 미관측9쌍. 원본 tick 일부와 제한된 외부 정책의 결합으로 M2 유지.

## 원본 근거 6게임 공통 설계 패턴 인덱스 (2026-12-11)

[원본 부분 실험 6게임에서 자동 재계산하는 설계 인덱스](design-pattern-evidence.json) · [기획 활용과 정확성 범위](../reports/cross-game-design-patterns-20261211.md). `python growth-models/build_design_pattern_index.py --check`로 신뢰 가능한 원본 동결 수치만 집계한다. 총 6개 패턴: 환생 보상 즉시 소비, 비선형 보상 생산, 단계 해금/재화 유동성, 목표 시간별 투자 역전, Decimal 1틱 오차, 구매 조건/리셋 자격 분리. 각 패턴은 원본 근거 파일·시작 조건·정량 지표·한계를 포함하며 **M3·자동 밸런스 적격 증가가 아니다**. 게임별 통화량을 직접 순위화하거나 신규 게임 수치를 임의 확정하지 않는다.

기존 원본 기반 **설계 패턴 조회**: `python growth-models/query_design_patterns.py --game dd` 또는 `python growth-models/query_design_patterns.py --pattern prestige-reward-spend-vs-save`. 관측 범위를 넘는 `--require-automatic-ready`는 오류로 차단하며 사용자 경제의 자동 밸런싱이 아니다.
