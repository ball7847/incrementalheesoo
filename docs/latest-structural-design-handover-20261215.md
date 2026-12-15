# 성장구조 설계 엔진 최근 개발 인수인계 — 2026-12-15 후반

> **사실 집계:** 저장소 `ball7847/incrementalheesoo`. PR은 반드시 GitHub의 최신 head SHA/10개 CI/병합 상태로 다시 확인한다. 아래의 '미병합'은 문서 작성 시점 스냅샷이며 나중에 바뀔 수 있다.

## 명확한 제품 목표

원본 6게임 CE·TPT·DD·Shark·IMR·AD의 비용/효과·해금·자동화·레이어·환생·마일스톤·보존·시간 축의 **대표 규칙**을 소스 근거/적은 수의 중요 경계로 조사하고, 기존·신규 게임의 **전체 성장구조**를 설계/검증한다. 실제 원본의 모든 구매시각 기록은 불필요하다. 사용자의 Shark 1회 엔딩 현실28일은 오프라인/방치/휴면시간이 섞인 비최적 실제 경험이므로, 최적 모델/내부 게임초/CPU 실행시간으로 환산하지 않는다.

E4/M3 **범위 제한 원본 성장구간2개**, 원본 전체 게임 인증 **0**, 엄격 자동 밸런싱 적격 **0** 유지. 합성 synthetic 구조 테스트와 원본 고정 SHA 연구는 서로 다른 검증 단위다.

## 최신 본선 구현 (전체 CI 10/10 성공 후 merge 완료)

- [#233](https://github.com/ball7847/incrementalheesoo/pull/233) 실제 localhost HTTP 통합 테스트, 파일/CSP/동일 출처, 입력/동시 계산 제한, 신 UI JavaScript 구문 검사. 100000틱까지 HTTP 단일 시나리오 보호. 독립 CPU wall timeout은 아직 없음.
- [#234](https://github.com/ball7847/incrementalheesoo/pull/234) 원본과 무관한 합성 레이어·환생·마일스톤·자동화 발생 사건/발동 성공률/반복 간격/미관측 구간 진단 CLI.
- [#235](https://github.com/ball7847/incrementalheesoo/pull/235) 후보마다 정책별 목표가 **너무 빠름/늦음/적격/미관측/콘텐츠 부재/정책 불가**인지를 구분하고 ablation은 관측 효과만 서술.
- [#236](https://github.com/ball7847/incrementalheesoo/pull/236) TPT `js/game.js`와 `js/layers.js` 원본 해시로 자동 Prestige 마일스톤/토글/업데이트 row 순서를 확인. CE/Shark/IMR/DD/AD와 동일한 interval 모델이 아님.
- [#237](https://github.com/ball7847/incrementalheesoo/pull/237) 로컬 성장구조 웹 화면에 진행·원인 진단 두 모드를 추가.
- [#238](https://github.com/ball7847/incrementalheesoo/pull/238) 입력값에서 자동화 획득비용·주기·해금조건·일괄 구매량을 조합하는 **신규 자동화 후보 생성**; candidate B, 다정책 비교.
- [#239](https://github.com/ball7847/incrementalheesoo/pull/239) **신규 마일스톤+종속 레이어 공동 생성**; 선행 의존성 깨지는 ablation은 실패로 기록하고 무효효과로 오인하지 않음.

## 작성 시점 신규 PR (검증·병합 재확인 필수)

- [#240](https://github.com/ball7847/incrementalheesoo/pull/240) 합성 환생 `reward_formula` = `max(minimum, floor((pre_reset_source/divisor)^power))`, power 정수1~4. 기존 고정 `reward_amount`와 단독 사용. source는 reset 대상. fixed vs hybrid와 legacy regression.
- [#241](https://github.com/ball7847/incrementalheesoo/pull/241) 보상 divisor/power/minimum 최대12 조합을 **레이어·마일스톤·반복 환생 목표시각**으로 평가. 선행 #240 병합 후 병합.
- [#242](https://github.com/ball7847/incrementalheesoo/pull/242) 자동화·마일스톤+레이어 생성 기능을 localhost UI에 노출, HTTP+JS 검증.
- [#243](https://github.com/ball7847/incrementalheesoo/pull/243) 적격 신규 구조만 `synthetic_growth_structure_design_v1` JSON 패키지로 내보냄; user_approved/applied=false. 적격이 아니면 package=null.

## 로컬 실행 재현

```bash
python -m unittest discover -s tests -v
python -m balance.structural_web_app --port 8766
python -m balance.structural_progression_diagnostics balance/examples/structural-progression-diagnostic.json
python -m balance.structural_design_explain balance/examples/structural-design-explain.json
python -m balance.automation_content_prototypes balance/examples/automation-content-prototypes.json
python -m balance.milestone_layer_prototypes balance/examples/milestone-layer-prototypes.json
python -m balance.structural_scenario_cli balance/examples/structural-dynamic-reset-rewards.json
python -m balance.reset_reward_curve_prototypes balance/examples/reset-reward-curve-prototypes.json
python -m balance.structural_design_package balance/examples/structural-design-package.json
```

마지막 3개 명령 중 `reward_formula` 및 신규 보상 탐색·패키지의 실제 main 지원 여부는 각각 #240/#241/#243 병합 여부를 확인해야 한다. 각 PR에서 전체 CI 10개가 HEAD SHA 기준으로 성공한 뒤 `merge` 방식으로 선행 #240→#241 포함 정리한다.

## 다음 우선순위

1. #240~#243의 최신 HEAD/CI 확인, 실패 로그 수정, 선행 의존성 유지하고 main 병합. 최신 SHAs 및 테스트 수를 실제 GitHub에서 재확인.
2. 재화·생산기→자동화→마일스톤+레이어→동적 환생 보상까지 하나의 **신규 4층 이상 합성 설계**에서 공동 후보 탐색/실제 원본 대표 체크포인트와 source provenance 구분.
3. 원본 6게임의 자동화 **초/게임초/틱/calc 호출/realTimePlayed ms**를 혼합하지 않는 타입 계약 및 fallback 보완. TPT 자동 Prestige는 source tick row order의 별도 native runtime 검증이 필요.
4. 유료 레이어와 환생 보상곡선의 재화/시간 병목, 장기 플레이 세션과 오프라인 정책, 실측 없는 행동시간 추측 금지, unobserved가 impossible로 승격하지 않는 검증 강화.
5. 사용자 게임에는 설계 제안 JSON만 출력하고 사용자 승인 후 별도 적용 단계 진행. 실제 게임이나 원본의 신규 콘텐츠 임의 확정 금지.
