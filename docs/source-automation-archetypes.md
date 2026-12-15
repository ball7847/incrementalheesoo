# 6게임 자동화 설계 원리 비교: 원본 근거와 전환 한계

`python -m balance.source_automation_archetypes --output /tmp/automation-patterns.json`

고정 원본 SHA-256이 확인된 각 게임의 자동화 관련 대표 코드 한 위치를 조사하고, 설계에 유용한 형태만 기계적으로 조회한다. CE의 tickDone 위상 / Shark의 calc(dt) 누적 시계와 단일 발동 / IMR의 calc 루프 기반 일괄 구매 / AD의 realTimePlayed 기록 시계 / DD의 구매기 토글을 구분한다. TPT도 `js/game.js`/ `js/layers.js`의 source-pinned 자동 Prestige/레이어별 자동 동작을 확인했다. [TPT 자동화 감사](tpt-auto-prestige-source-audit.md). 일반 합성 자동화의 주기 실행과 동일하게 간주하지 않는다.

`synthetic_design_knobs`는 새 게임의 합성 설계 엔진에 전달할 수 있는 **아이디어 범주**이지 원본 코드를 자동 변환할 수 있다는 표시가 아니다. source_game_automation_ready=false 및 original_game_parity_verified=false를 모든 항목에 유지한다. source 파일 SHA와 버전 commit 검증이 실패하면 보고서 생성을 중단한다. DD의 전체 배포 일부 CONFLICT도 유지한다.

원본 해금 시각/초 단위 정책/전체 초기화/오프라인이 판정된 것처럼 해석하지 않는다. 실제 인증은 각 원본 게임의 정상 실행 구간을 좁혀 별도 검증해야 한다.
