# 2026-12-15 — 원본 성장구간 검증과 신규 게임 성장 설계 도구 연결 현황

## 이 저장소가 만들고 있는 것

1. **원본 마이닝:** 검증 가능한 공식 게임 버전·원본 코드·브라우저 경로에서 구매/환생/생산/시간 체크포인트를 관측하고 보존.
2. **범용 성장 설계 엔진:** 새 게임의 재화·생산율·강화 비용·환생 보상·선행 조건·리셋·정책을 선언하고 수치 실험·시각·재화 유동성·Paretο 정책을 비교.
3. **증거 연결:** 선언된 시작·정책·시계·이벤트 처리 단계가 같을 때만 원본 관측과 모델을 대조. 매 시점 재화 잔액과 생산율의 실제 오차/원본 파일 바이트 SHA도 확인.

이 **세 부분이 실제 구현되어 연결되는 중**이지만, 모든 원본 메커니즘의 자동 추출·자동 밸런싱은 아직 아니다.

## 검증된 원본 경로와 도구 기능

| 원본/도구 | 실행 근거 및 코드 | 현재 확인 범위 |
|---|---|---|
| TPT 실제 Vue 원본 | [#136](https://github.com/ball7847/incrementalheesoo/pull/136) · [#139](https://github.com/ball7847/incrementalheesoo/pull/139) | p11 즉시/2초 지연/미구매 3정책, 87개 시각×Points/P Points/Points-s=261수치. 최대 Points 절대오차 2e-14, 나머지0. 50ms 캐시 갱신 순서가 UI 환생 시각 10.05·12.05초를 설명. |
| Shark 원본 Prestige | [#137](https://github.com/ball7847/incrementalheesoo/pull/137) · [#141](https://github.com/ball7847/incrementalheesoo/pull/141) · [#142](https://github.com/ball7847/incrementalheesoo/pull/142) | 공식 56파일 검증, 실제 Prestige UI 3회까지 3정책. 조기 p1/2회차 후 p1/저축의 세 번째 UI 10598.7/14880.1/19161.5 가상 게임초. |
| Shark 의사결정 증거 | [#143](https://github.com/ball7847/incrementalheesoo/pull/143) · [#144](https://github.com/ball7847/incrementalheesoo/pull/144) · [#146](https://github.com/ball7847/incrementalheesoo/pull/146) | 3개 원본 JSON 바이트 SHA 확인, 세 번째 Prestige까지 총시간 최소 vs 그 시점 사용 가능 Shard 최대의 2목적 Pareto. 조기 투자/저축 비지배, 두 번째 후 구매는 조기 투자에 지배됨. |
| Calculator Evolution 실제 UI 구매 | [#147](https://github.com/ball7847/incrementalheesoo/pull/147) · [#148](https://github.com/ball7847/incrementalheesoo/pull/148) | 공식 13개 소스·새 Chromium 33ms, CPU/Base shop+program 실제 DOM 클릭 5정책×49개=245시점. 239.976초 Money, 구매 시각, Money/s가 기존 부분 원본 VM과 일치. #148의 전체 CI/최신 병합 상태는 별도 조회. |
| 범용 수치 곡선 검증 | [#138](https://github.com/ball7847/incrementalheesoo/pull/138) · `balance/curve_observations.py` | `compare-curve`: 재화 잔액·생산율을 동일 정책/시각/이벤트 단계에서 지정 허용오차로 대조, SHA-256 파일 검증 옵션, 차이 시 CI 실패 옵션. |
| 범용 새 게임 설계 | [#124~#135](https://github.com/ball7847/incrementalheesoo/pull/135) · [#145](https://github.com/ball7847/incrementalheesoo/pull/145) | 2계층 환생·비용·경과시각·강화와 환생 정책, 복수 파라미터 탐색, 마일스톤·환생 타이밍, 출처 캐시 판정, 목표 **이벤트 바로 뒤의 미사용 재화**를 기준으로 한 Pareto 선택. |

## 바로 재현하는 도구

```sh
# 전체 Python 회귀
python -m unittest discover -s tests -v

# 공식 원본의 고정 이벤트 비교
python growth-models/tpt_ui_vm_boundary_contrast.py --check

# 신규 설계 경제의 정책별 이벤트시간·유동성 2목적 Pareto
python -m balance policy-frontier \
  balance/examples/goal-event-frontier-economy.json \
  balance/examples/goal-event-frontier-policies.json \
  --goal reach_five --currency shards

# 공식 TPT 별도 원본 실행 JSON이 있을 경우 같은 게임초/같은 단계의 잔액·생산율
python growth-models/tpt_original_to_generic_curve.py \
  --trace tpt-original-point-curve.json --check

# Shark 두 원본 환생 파일을 받은 경우 원본 바이트 SHA까지 검사
python growth-models/shark_third_native_policy_analysis.py \
  --buy-p1 shark-third-prestige-buy-p1-result.json \
  --save-shard shark-third-prestige-save-shard-result.json \
  --verify-original-bytes --check

# CE 전체 원본 브라우저 JSON 다섯 개를 같은 폴더에 받은 경우
python growth-models/ce_original_shop_policy_analysis.py \
  --source-dir DIR_WITH_5_ORIGINAL_JSONS --check
```

원본 바이트와 비교하는 두 명령은 실제 원본 브라우저 결과 JSON 파일이 필요하다. 외부 코드와 독립적으로 확인하지 못한 값을 `original_runtime_verified=true`로 처리하지 않는다.

## 중요한 한계

- 조사 대상 6게임. 기존 정규화 2551건·수식47종·레거시14구간/72정책/34비교쌍은 **기존 자료**이며 신규 실험 결과와 중복 합산하지 않는다.
- **공식 E4/M3 제한 구간 2개**, 전체 게임 인증 **0개**, 엄격 자동 밸런싱 적격 **0개**. 지금 추가한 Shark/CE 경로는 M2 한정이다.
- 공식 소스 SHA와 공개 배포의 TPT index.html 및 DD 일부 SHA 불일치, 원본 스크립트 가상 게임초/사람 벽시계 시간 차이를 계속 보존한다.
- 최적 전략은 관측된 유한한 정책 집합에서의 **비지배 집합**일 뿐 게임 전체의 전역 최적해가 아니다. 원본에서 추출한 메커니즘을 사용자 게임의 수치에 기계적으로 적용하거나 자동 승인하지 않는다.

## 다음 개발 우선순위

1. 원본 CE의 CPU/Base 5정책 체크포인트에서 **구매 직전/직후 투자비·수익률·손익분기 시간**을 정량 대조해 게임별 결정을 소스-검증형 범용 지표에 연결한다.
2. Shark 세 번째 환생 이후 p1 Level2/재투자와 더 긴 회차를 별도 원본 정책으로 검증한다. 지금의 두 목적 Pareto를 3정책 관측 범위 이상으로 일반화하지 않는다.
3. 아직 도달하지 않은 다른 시스템 원본 경로(AD 복수 차원, CE Reboot/Quantum, IMR 상위 Rank, DD 장기 생산)를 **기존 엄격 인증 단계와 분리**하여 독립적으로 확장한다.
4. 설계 도구는 사용자가 입력한 목표 도달시간·수치 범위·목표 이벤트 재화 보유를 동시에 검증하도록 강건 정책 탐색을 확장한다. 실제 원본의 교차 확인 없는 결과는 항상 설계 후보 상태로 둔다.

## 바로 작업을 재개하는 법

위 목록은 **수치와 코드·실측 증거의 기준**이다. 실제 병합 상태나 CI는 반드시 최신 GitHub의 해당 PR head SHA 및 실행을 다시 조회한다. 보고서의 현재 시제는 추후 새 실행에 의해 달라질 수 있다. 저장소 루트 [HANDOVER](../HANDOVER.md), [TASKS](../TASKS.md), [balance README](../balance/README.md)에서 이 문서로 진입하도록 연결한다.
