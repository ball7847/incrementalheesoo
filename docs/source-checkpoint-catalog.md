# 6개 원본 게임 대표 성장 사건 — 시계·증거 고정 카탈로그

`python growth-models/source_event_checkpoint_index.py --check`

이 카탈로그는 원본 저장소 전체를 재구축하거나 게임의 모든 구매 시각을 생성하지 않는다. Shark의 첫 환생·p1 투자 후 둘째 환생 가능 구간, TPT p11 이후 둘째 환생 클릭, DD Dragon2/Alchemy, IMR Rank2, CE Money·digit 전환, AD 최초 Dimension 구매 건수의 **대표 이벤트 22개**만 기존 동결 JSON에서 발췌한다.

각 사건은 원본 데이터 파일의 Git blob SHA-1, 필드 경로, 명시된 시계 근거, 정책상의 시간 원점을 지닌다. `--check`는 저장소 파일 바이트 SHA와 관측값 및 시계 메타데이터가 동결 자료와 일치하는지 확인한다. 특히 Shark의 `since_first_reset`과 TPT 초기 시간, DD 0.5초 호출, IMR 50ms 및 CE 33ms 게임 시계, AD 약 10초 현실 관측을 서로 변환하지 않는다. AD 구매 시각은 **미관측**이며 구매 건수(1회)만 기록한다.

선정 사건은 6게임 전체 성장·원본 런타임 M3 인증, 실제 사람의 28일 Shark 완료시간, 최고 효율 플레이, 자동 밸런스 적격을 의미하지 않는다. `original_full_game_parity_verified=false`, `automatic_balance_ready=false` 상태를 유지한다. 오리지널 배포 SHA 충돌(TPT/DD)도 기존 원본 조사문서의 제약을 따르며 자동 해소하지 않는다.

차기 마이닝은 주요 자동화 첫 실행/새 레이어 첫 진입/대표 초기화 전후를 **정상 원본 상태·동일 정책·증거 SHA**로 추가하는 방식으로 진행한다.


## 2026-12-15 대표 사건 확장

최초 환생, 환생 보상 업그레이드 구매 및 두 번째 환생, Dragon/Fire/Alchemy 진행, IMR Rank 1·2·초기화 뒤 Muscler, CE Money 증가, AD Dimension 구매/미구매 **건수**를 포함해 총 22개로 확장했다. 모든 사건은 이미 동결된 동일 원본 JSON 파일에서 값과 필드 경로를 직접 대조한다. 최적 플레이, 원본 전체 게임 인증, 원본 자동화의 모든 경로 검증으로 확대 해석하지 않는다.
