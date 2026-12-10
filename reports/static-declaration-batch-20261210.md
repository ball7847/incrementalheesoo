# TPT·DD 정적 선언 정규화 보고 (2026-12-10)

## 이번 배치

| 대상 | 원본 후보 | 신규 레코드 | 범위 |
|---|---:|---:|---|
| Prestige Tree Rewritten 1.3.1 | 531 | 531 | 계층·업그레이드·마일스톤·업적·생산시설·챌린지·리미터의 정적 선언 및 동적 콜백 **이름** |
| DodecaDragons 웹 1.0.0 계열 | 820 | 244 | 초기 상태 선언 235개 및 Hell 계층 이름 9개 |
| 합계 | | **775** | 원본 실행 결과가 아닌 출처 고정 정적 스냅샷 |

추가 전에는 6개 게임 정규화 레코드 700개, 이번 775개 추가 후 **1,475개**이다. 기존 47개 수식 레코드는 변경하지 않았다.

- TPT: 12 → **543** 레코드 (기존 12 + 531). 기존 대표 수식/효과는 보존.
- DD: 466 → **710** 레코드 (기존 13 + 비용 153 + 업적 300 + 상태·명칭 244).
- CE 187, Shark 7, IMR 7, AD 21은 기존 수치 유지.

## 출처와 검증의 의미

- 후보별 파일 URL, 고정 SHA-256, 원본 코드 줄 위치, 버전 식별자를 정규화 레코드에 보존했다.
- `VERIFIED` 상태는 **기록된 정적 선언과 데이터 필드가 고정된 출처에 존재한다는 의미에만 한정**된다.
- TPT `dynamic_callbacks`는 실행 검증이 아닌 **함수명 목록**이다. `static_fields`와 구분하여 저장했다.
- DD `initial_value`는 기본 상태 선언이며 실제 저장 복구, 리셋, 잠금 해제, 자동화 동작은 검증하지 않았다.
- `runtime_effect_verified`, `cost_formula_verified`, `unlock_verified`, `reset_verified`의 false를 완료 표시로 수정하지 않는다.
- 각종 정적 후보가 실제 플레이 콘텐츠와 1:1인지는 불확실하다. 후보/레코드의 일치 비율을 전체 게임 완성률로 해석하지 않는다.

## 재현과 데이터 검색

```sh
python tools/normalize_source_candidates.py tpt --check
python tools/normalize_source_candidates.py dd --check
python -m unittest discover -s tests -v
python database/query.py audit
python database/query.py records --game tpt --kind prestige
python database/query.py records --game dd --kind game_specific
```

`games/tpt/declaration-records.json`, `games/dd/state-records.json`은 각각 원본 인벤토리에서 재생성 가능하다. 기존 `database/query.py`의 SQLite 생성 작업에 두 신규 매니페스트를 포함시켰다.

## 미완료 작업

1. TPT 콜백의 실제 비용/효과/초기화 및 다중 계층 전이 실행 검증.
2. DD 초기 상태 235개에 실제 저장·초기화·마이그레이션 경로 연결.
3. DD 비용 상수 153개에 동적 비용 함수 적용 순서 대조.
4. TPT 및 DD 후반 콘텐츠 도달 시간/오프라인 재현.
