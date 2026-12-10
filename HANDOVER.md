# 작업 재개

작업 루트는 `/workspace/incremental-mining`이다. 자율 수행 지시에 따라 다음 미완료 작업에 바로 착수한다. [PROGRESS.md](PROGRESS.md)와 [TASKS.md](TASKS.md)를 보고 최근 커밋과 변경 여부부터 확인한다.

1. `git log --oneline -8`, `git status --short`, `python database/query.py audit`로 버전과 현황을 확인한다.
2. `python tools/fetch_evidence.py all --directory ../work`는 배포 해시 캐시를 복구한다. AD 원본의 추가 소스는 [AD 재현 절차](games/ad/README.md)를 따른다.
3. `python -m unittest discover -s tests -v`와 게임별 README의 체크를 실행한다. 고정 SHA가 불일치하면 먼저 이전 기준을 찾는다.
4. CE 8개 연구의 두 통화 비용·레벨·선행을 보강하고 후속 Quantum·Singularity 배율 순서를 정리한다. `games/ce/extract.cjs`가 생성 원본이다. 원본 실행에서만 관측된 결함은 이슈와 위치를 남기고 원본을 수정하지 않는다.
5. TPT의 layer 콜백을 목록화하고 DD 중앙 스크립트의 상태 이전 표를 확장한다. Shark·IMR 및 AD의 후속 단위는 각 게임 README와 [TASKS.md](TASKS.md)에 있다.
6. 분석 후보의 핵심 수치, 코드 조건, 정수화, 배율 순서를 정규화하고 독립 테스트를 추가한다. 원본 코드와 에셋은 외부 캐시에 둔다. 파생 DB는 다시 생성한다.
7. 단계별 결과·범위·실패·다음 시작점을 업데이트하고 변경 사항을 커밋한다.
