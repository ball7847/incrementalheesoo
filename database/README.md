# 통합 조회와 커버리지 감사

Python 3에서 `jsonschema`를 사용한다. SQLite 색인은 `sources/games.json`, `sources/deployment-evidence.json`, `games/<game>/records.json`, `games/<game>/formulas.json`, `games/<game>/inventory.json`을 읽어 생성한다. `games/<game>/<version>/`도 같은 형식으로 읽는다. 레코드와 증거, 그리고 인벤토리의 원본은 이 JSON 파일이다. 생성한 SQLite 파일은 Git에 추가할 필요가 없다.

```sh
python database/query.py games
python database/query.py deployment --game dd
python database/query.py records --kind formula --search softcap
python database/query.py records --game ce --kind prestige
python database/query.py candidates --game tpt --kind prestige
python database/query.py audit
python database/query.py relationships --game ce --format mermaid
python database/query.py build /tmp/incremental.sqlite
python database/query.py --index /tmp/incremental.sqlite audit --game ad
python -m unittest discover -s tests -p test_database_query.py -v
```

조회 결과는 JSON이다. `records`는 공통 스키마를 통과한 레코드를, `candidates`는 정규화 전 게임별 인벤토리 항목을 반환한다. 검색은 영문 대소문자를 구분하지 않으며 한글과 특수문자를 그대로 검색한다. 원본 URL·해시·줄 위치를 각각 `records`의 `evidence`와 `candidates`의 출처 필드에 유지한다.

감사는 버전별 레코드 상태·종류, 실행 증거가 첨부된 레코드 수, 수식 검증 메타데이터가 기록된 수, 동일 게임·동일 버전에서 해결되지 않은 관계, 배포 파일 일치 상태를 보여준다. 후보 수는 발견한 원시 인벤토리 크기다. 후보의 `status`와 분석 범위 `detail` 또는 `coverage`는 원문의 상태값을 그대로 집계한다. 같은 ID의 정규화 레코드가 있으면 연결 수를 별도로 집계한다. `coverage_complete: true`가 명시되고 `total_content`가 해당 버전의 고유 ID가 있는 후보 배열 전체 크기와 일치할 때만 검증 비율을 계산한다. `VERIFIED`, `runtime_observation` 출처와 수식 검증 메타데이터를 각각 집계한다. 수식 메타데이터의 집계는 기록 여부를 표시하며 재실행 결과는 각 게임의 테스트에서 확인한다.

리뷰어나 자동 도구에서 SQLite를 직접 사용하는 경우 `games`, `deployment_files`, `versions`, `records`, `evidence`, `relationships`, `inventories`, `inventory_candidates`를 조회한다. 레코드와 관계의 키는 게임 ID, 버전 ID, 레코드 ID의 조합이다. 관계 대상이 명시됐지만 아직 작성되지 않은 레코드는 `unresolved_relationships` 뷰에 표시된다. 다른 버전의 동명 레코드는 자동 연결되지 않는다.

관계 JSON에는 양쪽 ID, 버전, 관계 종류, 조건을 포함한다. Mermaid 출력에서 대상 레코드가 미작성인 경우 점선 테두리를 사용한다.
