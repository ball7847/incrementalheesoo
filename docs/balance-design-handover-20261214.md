# 성장 구조 설계 도구 — 2026-12-14 기능 개발 및 인수인계

## 목적과 원본 마이닝 구분

목표는 **사용자가 작성한 신규 증분형 경제**에서 목표 해금/구매/프레스티지 시간을 지정해, 비용과 생산 매개변수의 후보를 탐색하고 재현 가능한 경제 JSON 초안을 만드는 것이다. 공식 원본 6게임의 분석 자료는 별도 증거이며 아래 도구의 숫자를 원본 게임 정상 플레이로 표기하지 않는다.

## 이번 개발 단위와 병합 순서

1. [#117](https://github.com/ball7847/incrementalheesoo/pull/117) 세 게임 원본 고정 관측을 재계산한 파생 정책 비교 — main 병합.
2. [#118](https://github.com/ball7847/incrementalheesoo/pull/118) `balance design` 단일 수치·다중 마일스톤·절반 틱 대조 — main 병합.
3. [#119](https://github.com/ball7847/incrementalheesoo/pull/119) `--best-config` 와 `--require-deadlines`로 검토 가능한 JSON 내보내기 — latest main으로 트리 재구성 완료. 최신 HEAD CI 전체 성공 확인 후 병합.
4. [#120](https://github.com/ball7847/incrementalheesoo/pull/120) `design-grid`: 2~3개 매개변수의 최대 125개 기본/625개 상한 후보, 전체 실행 최대 500만 추정 틱과 선택적 절반 틱 재검증. #119를 기초 브랜치로 사용하므로 **#119 병합 후 main 기반으로 재구성**할 것.
5. [#121](https://github.com/ball7847/incrementalheesoo/pull/121) `design-grid`의 실제 N번째 구매·프레스티지 목표. #120 선행, 후속 브랜치의 병합 이력 정리가 필요할 수 있다.

**주의:** squash 병합 후 연결 PR에서 GitHub `mergeable_state=dirty`가 나타날 수 있다. 이 경우 현재 main의 tree를 기본으로, 해당 PR이 실제 변경하는 blob만 `create_tree`에 합성하고 새 커밋을 만든 뒤 expected head SHA lease를 적용하여 rebase한다. 과거 전체 트리를 복사하면 #117 등 다른 작업을 삭제할 수 있으므로 금지.

## 사용 예

```sh
python -m balance simulate balance/sluice.json --summary

python -m balance design balance/examples/two-goal-economy.json \
  --goal first_upgrade=3 --goal second_unlock=6 \
  --parameter /currencies/coins/rate --low 1 --high 3 --samples 3 \
  --verify-half-step

python -m balance design-grid balance/examples/two-goal-economy.json \
  --goal first_upgrade=3 --goal second_unlock=6 \
  --vary /currencies/coins/rate=1:3:3 \
  --vary /milestones/first_upgrade/threshold=6:8:2 \
  --verify-half-step --require-deadlines \
  --best-config /tmp/selected-economy.json
```

이 명령은 해당 기능 PR이 병합된 후 main에서 사용할 수 있다. `prestige:review#1`, `prestige:review#2` 같은 반복 이벤트 목표는 #121 이후에만 사용할 수 있다.

## 검증

- `python -m unittest discover -s tests -v`
- `python -m unittest discover -s tests -p 'test_balance_designer.py' -v`
- `python -m unittest discover -s tests -p 'test_balance_design_export.py' -v`
- `python -m unittest discover -s tests -p 'test_balance_grid.py' -v`
- `python -m unittest discover -s tests -p 'test_balance_event_goals.py' -v`
- 현재 각 PR 최신 HEAD를 기준으로 GitHub Actions 상태를 다시 조회한다. **오래된 성공 로그로 최신 HEAD를 병합하지 않는다.**
- 테스트가 Decimal 객체의 `'6'` vs `'6.0'` 직렬화 표현에 의존하지 않도록 숫자 비교를 사용한다.
- 기존 `simulate`, `fit`, `sensitivity`, 원본 증거 JSON/CSV/SQLite, 원본 파일 SHA를 변경하지 않는다.

## 아직 구현되지 않은 것

- 4개 이상 경제 변수의 고차원 최적화, 제약 기반 최적화 및 전역 최적 보장
- 다중 층위 경제를 검증된 상태 전이로 연결하는 범용 게임 스키마
- 공식 원본 게임 여섯 종의 전 구간 교차 인증
- 복합 자동화/오프라인/확률/임의 JS 효과의 완전 동등 재현
- 실제 플레이어 평균 시간의 예측, 인간 행동 모델
- 신규 게임 코드로 자동 배포/자동 밸런스 승인

현재 독립 범위 한정 E4/M3 마이닝 인증 구간은 두 개이며, 전체 게임 완전 인증 0·엄격 자동 밸런싱 적격 0을 유지한다. 새 경제 설계 후보는 사람이 검토하고 승인할 수 있는 초안으로 취급한다.
