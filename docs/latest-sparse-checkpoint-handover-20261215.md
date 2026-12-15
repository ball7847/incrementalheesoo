# 2026-12-15 성장구조 마이닝 이어받기 — 드문 관측·실행 여부·원본 시계

> 이 파일은 본문 위 과거 핸드오버를 대체하는 **최신 연결 문서**다. PR 상태는 작성 순간의 스냅샷이므로 최신 GitHub HEAD·10개 Actions 체크를 항상 다시 조회한다.

## 사용자 확정 목표

- 원본 6게임 Calculator Evolution(CE), Prestige Tree Rewritten(TPT), DodecaDragons(DD), Shark Incremental, Incremental Mass Rewritten(IMR), Antimatter Dimensions(AD)의 강화 수치뿐 아니라 **자동화 해금/실행, 다음 레이어, 초기화/보존, 마일스톤, 게임 진행 시계**의 근거를 채굴한다.
- 엔진은 신작 게임의 **기존 콘텐츠 수치 교정 + 신규 생산기·자동화·마일스톤·레이어·환생 구조 공동 설계·적격 검증·사전 동의 기반 구현안 출력**을 돕는다.
- 원본 수주 장기 플레이의 **모든 업그레이드 구매시각**을 기록하거나 원본 전체 게임을 실시간으로 재현하지 않는다. 중요한 체크포인트만 정밀 확인하고 나머지는 보수적으로 구간/미관측/검열 처리한다.
- 사용자가 Shark Incremental 1회 엔딩까지 **현실 28일**이 걸렸다는 정보는 실경험 1개일 뿐 최적화 지표가 아니며, 인게임 초, source tick, active manual time, off-line time으로 자동 환산할 수 없다.
- 기존 E4/M3 원본 한정 대표 구간2개, 전체 원본 게임 인증0, 엄격 자동 밸런스 적격0의 증거 수준을 임의 상향하지 않는다.

## 구현 및 테스트된 신규 구성요소

| PR | 기능과 경계 |
|---|---|
| [#249](https://github.com/ball7847/incrementalheesoo/pull/249) | `structural_dependency_audit.py`: layer/milestone/automation/reset 간 정적 선행조건 그래프, SCC 순환 및 영향을 받는 노드, 선언된 재화 생산원. 0회 환생 선행조건의 허위 순환 방지는 #255. |
| [#250](https://github.com/ball7847/incrementalheesoo/pull/250) | 해당 그래프·재화 공급원 경고를 127.0.0.1 구조 설계 웹 UI에 연결. |
| [#251](https://github.com/ball7847/incrementalheesoo/pull/251) | DD pinned repo `script.js` 업데이트: `setInterval(updateLarge,500)`, wall-clock delta 생산, 개별 bulk 구매/automatic gate 분리. `script.js` **배포 캡처 CONFLICT**는 남아 있어 운영 사이트 검증이라고 주장 불가. |
| [#252](https://github.com/ball7847/incrementalheesoo/pull/252) | `structural_content_coverage.py`: 목표 도달 후보라도 추가 자동화가 **실제로 실행**됐는지/추가 레이어·마일스톤·환생이 발생했는지 분리. 자동화 해금/활성화만으로 사용됐다고 판단하지 않는다. |
| [#253](https://github.com/ball7847/incrementalheesoo/pull/253) | `sparse_checkpoint_windows.py`: 동일 선언 시간축에서 최초 사건을 `(마지막 미발생 체크포인트, 최초 확인 체크포인트]`로만 기록. 미관측·right censor·0개 관측 구별. |
| [#254](https://github.com/ball7847/incrementalheesoo/pull/254) | 체크포인트 구간 웹 UI. #250 변경과 충돌 없이 합친 갱신 HEAD가 존재. 병합 전 재확인. |
| [#255](https://github.com/ball7847/incrementalheesoo/pull/255) | `reset_count_at_least=0`은 초기부터 참이므로 그래프 dependency edge를 만들지 않는 교정. |
| [#256](https://github.com/ball7847/incrementalheesoo/pull/256) | `sparse_checkpoint_model_comparison.py`: 동일 합성 게임초만 모델 실제 사건과 구간 비교. 늦음/너무 이름/검열 일치(미검증)/부족을 분리. |
| [#257](https://github.com/ball7847/incrementalheesoo/pull/257) | 합성 체크포인트 vs 모델 비교 웹 UI. 선행 PR #256/#254 병합 이후 같은 UI 파일 충돌 수동 통합 필요. |
| [#258](https://github.com/ball7847/incrementalheesoo/pull/258) | `content_covered_design_export.py`: 목표시간 + 모든 **신규 구조 오브젝트 실제 사용** 조건을 통과해야 미승인 JSON 설계안을 내보냄; 그렇지 않으면 `package:null`. 기존 경제 액션/재화 변경의 실사용은 별도. |
| [#259](https://github.com/ball7847/incrementalheesoo/pull/259) | `structural_bottleneck_explain.py`: 정적 구조 순환과 동적 시뮬레이션 미발생을 비교해 '잠재 선행조건 교착'과 '기한 내 미관측'을 분리. 원본 게임 문제라고 추정하지 않음. |
| [#260](https://github.com/ball7847/incrementalheesoo/pull/260) | `sparse_window_design_portfolio.py`: A/B/C 유한 후보의 모델 사건들이 지정 checkpoint 구간에 드는지 평가. **중간값 구매시각을 생성하지 않고**, 전부 관측된 호환 후보만 선정하며 최악 정책 종단 재화로 정렬. |

이 표의 코드는 PR 브랜치에서 생성 및 CI 테스트되었으며, 해당 코드의 실제 main 포함 여부는 매번 merged_at 조회가 필요하다. source provenance와 합성 검증은 여전히 분리한다.

## 재현 명령

```bash
python -m unittest discover -s tests -v
node --check web/structural-workbench/app.js
python -m balance.structural_web_app --port 8766
python -m balance.structural_dependency_audit balance/examples/structural-dependency-audit.json
python -m balance.structural_content_coverage balance/examples/structural-content-coverage.json
python -m balance.sparse_checkpoint_windows balance/examples/sparse-checkpoint-windows.json
python -m balance.sparse_checkpoint_model_comparison balance/examples/sparse-checkpoint-model-comparison.json
python -m balance.content_covered_design_export balance/examples/structural-content-coverage.json
python -m balance.structural_bottleneck_explain balance/examples/structural-bottleneck-explain.json
python -m balance.sparse_window_design_portfolio balance/examples/sparse-window-design-portfolio.json
```

명령이 main에 아직 없다면 명시된 PR HEAD를 체크아웃해 검증한다. HTTP 테스트는 `tests/test_structural_http.py`, 모델/패키지 재실행 감사는 `tests/test_structural_design_package_audit.py`를 포함한다.

## 이어서 해야 할 우선순위

1. [PR 목록](https://github.com/ball7847/incrementalheesoo/pulls)에서 #254·#257·#258~#260 최신 전체 CI 10/10 확인, 오류 수정, **UI conflict 병합** 후 main 병합. CI가 하나라도 pending/fail이면 완료로 처리하지 않는다.
2. 핵심 목표인 **원본 게임 source-anchored 대표 체크포인트**를 게임별로 3~10개 묶고, 업그레이드/자동화/레이어/환생/마일스톤의 첫 발생 구간 증거 및 소스 해시를 연결한다. DD 운영 `script.js` 충돌을 해소하지 않고 배포판 인증 금지.
3. 시간축 타입 계약: CE `tickDone`, TPT·IMR calc dispatch, Shark calc(dt) 누적 및 단일 trigger, DD nominal 500ms callback + Date.now delta, AD `realTimePlayed` ms. 동일 초라고 가정한 무증거 변환을 금지한다.
4. 본체 엔진의 4레이어 이상 여러 정책/마일스톤/반복 환생과 신규 콘텐츠 공동 탐색을 원본 **지원되는 한정 구간**의 정확성 평가에 연결하되, 인간 조작 시간/전체 엔딩 소요 실측 없으면 예측 인증하지 않는다.
5. 수치 제안은 원본/유사/가상 출처를 표시하고 기본적으로 미승인 JSON 패키지에만 출력한다. 사용자가 승인하기 전 기존 게임의 규칙을 수정하지 않는다.
