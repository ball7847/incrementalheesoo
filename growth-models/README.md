# 성장 모델 자료 운영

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

- [기계 판독 구간 레지스트리](segment-registry.json): **6개 게임, 7개 구간, 33개 실험 정책**, 목표 시간 기록 27개·미도달/미관측 6개. E/M은 기존 근거 범위 내에 보수적으로 분류한다.
- [동일 구간 정책 비교](policy-comparisons.json): **11쌍**, 양쪽 도달 9쌍·비교 불가 2쌍. [재계산](compare_policies.py) · [전체 평가 보고서](../reports/growth-segment-portfolio-20261211.md).
- 생성/재현: `node --expose-internals growth-models/build_registry.cjs --check`(TPT 원본 Decimal 캐시 필요)와 `python growth-models/compare_policies.py --check`; Python/Node CI에 연결한다.
- **중요:** 이들은 **기존 실험의 표준화**, 정상 플레이 재생 또는 독립 실행 모델 정확성 인증이 아니다. 모두 M2 이하로 기록하고 자동 밸런싱 투입 플래그는 끈 상태를 유지한다.

## 원본 E3 부분 통합 증거: TPT 리셋 후 상태 (2026-12-11)

[TPT 초기 8개 계층에서 실제 rowReset+layerDataReset 통합 상태](../reports/tpt-early-integrated-rowreset-20261211.md) 24개를 추가했다. 이는 **일부 원본 함수가 결합된 E3 부분 증거**로서, 원본 시간을 계산하는 M3 성장 구간과 구별한다. 기존 TPT 축소 초기 모델 `tpt-prestige-two-15s`의 수준은 **M2 유지**.

## TPT 최초 Prestige 요구·보상 원본 경계 (2026-12-11)

[원본 P 획득 공식·실제 리셋 분기 11개 상태](../reports/tpt-first-prestige-native-boundaries-20261211.md). Points10→P1, 40→P2, 90→P3. 이는 기존 TPT 15초 축소 성장 모델이 사용한 프레스티지 보상의 **기본 원본 경계 근거**를 확대하지만, 생산·구매·정상 플레이 도달 시간은 여전히 검증되지 않았으므로 M2를 유지한다.
