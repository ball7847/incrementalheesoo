# TPT·CE·AD 원본 주입 상태 기반 초기화 전후 비교

기존 동결 원본 실행 관측 자료 3개(JSON Git blob SHA 고정)를 통해 **10개 선택 사례**의 환생/초기화 전후 필드를 비교한다. 새로운 원본 플레이나 파일 수정은 없으며, 값 변경·원본 SHA 변경·근거 범위를 넓히는 인증 플래그를 거부한다.

- **TPT**: source rowReset + doReset, 조건 없음/특정 업적/모든 조건에서 p 업그레이드가 초기화되거나 남는 사례. 원본 레이어 등록·전체 rowReset/화면/일반 진행 재현이 아님.
- **CE**: original Quantum reset/action 원본 함수, 주입된 RP와 Money 및 q36 보존. 실제 순차 플레이/화면 누락.
- **AD**: original Dimension Boost/Galaxy 초기화 경계, 주입된 dimension 수량과 mocked external operations. 외부 엔진·일반 플레이는 검증하지 않음.

`python growth-models/original_reset_boundary_catalog.py` 및 `python -m unittest discover -s tests -p 'test_original_reset_boundary_catalog.py' -v`로 검증한다. 로컬 UI에서 '원본 환생 전후 보존 비교' 선택 시 파일이 재검증된다. 원본의 **실제 해금/환생 시각은 확인할 수 없다**. 이 관측을 합성 모델의 환생 보존 상태 감사(`reset_transition_audits`)와 동등한 원본 인증으로 사용하면 안 된다.


## Shark Incremental 추가: 원본 첫 Prestige DOM

원본 Chromium 신규 실행에서 실제 게임 Prestige 버튼 및 확인 팝업을 클릭해 `6387.1` **합성 게임초** 동시점의 `beforeReset/afterReset`을 기록한 `games/shark/first-prestige-7200-dom-reset-summary.json`을 Git blob SHA로 고정한다. fish/totalFish, Shark 레벨, s1/s2/s3, shard, 총 shard, Prestige 횟수, 기능 해금 및 동일 시계 11개 필드를 검증한다. TPT·CE·AD 원본 주입 상태와 달리 이 사례는 Chromium 원본 DOM 경로지만, 정상 인간 플레이의 실제 해금 시간·Shark 전체 게임 진행·최적화 인증이 아니다. 필드 `fishRate`는 원본 캐시 갱신 전 값이므로 이 전후 비교에서 의도적으로 제외했다.
