# Shark 두 번째 Prestige: 실제 원본 브라우저 연속 경로 대조

## 연구 목표와 보수적 범위

[원본 고정 커밋](https://github.com/MrRedShark77/shark-incremental/tree/7c4003568bc62e070cb35e612674efce9ee2ef90), SHA-256 고정 게임 파일 56개와 실제 Chromium UI를 사용하여 두 정책을 **각각 독립된 게임 초기 상태에서** 실행한다. 두 정책은 공통으로 원본 첫 Prestige 요구 `totalFish >= 1e36`을 충족한 다음 실제 Prestige/확인 팝업 UI에서 6,387.1 가상 게임초에 첫 리셋을 실행한다. 리셋 직후 원본 수익 캐시가 정상적으로 다음 tick에 재계산되도록 기다린다.

비교 정책은 (A) 처음 획득한 Shard1을 보유한 채 Shark 레벨·s1/s2/s3에 투자하는 정책과 (B) 첫 리셋 후 0.1초에 `p1` 버튼을 실제 구매한 뒤 동일하게 Shark 레벨·s1/s2/s3에 투자하는 정책이다.

- **목표 이벤트**: 첫 리셋 이후 두 번째 Prestige 가능 조건을 처음 관측한 시각. 실제 가능 상태가 생기면 다음 원본 UI tick에 다시 Prestige 버튼을 클릭하고 보상/초기화를 검사한다.
- **종료**: 두 번째 리셋 완료 또는 첫 리셋 이후 3,600 가상 게임초. 시간이 끝나도 조건을 달성하지 못했다면 시간은 `null`, 결측 사유는 `not_observed_within_3600_post_reset_game_seconds`으로 보존한다.
- **공통 검증**: 56파일 SHA, 최초 6,387.0/6,387.1초 상태, 첫 보상 Shard1, 기존 [120초 회복 실측](../games/shark/post-prestige-p1-120s-summary.json)의 정책별 Fish/누적 Fish/생산율 및 강화 상태 재현.
- **재현 명령**: [브라우저 소스 코드](../games/shark/second-prestige-browser.cjs)와 [GitHub 전용 CI](../.github/workflows/shark-second-prestige-browser.yml). 워크플로는 원본 GitHub 소스를 같은 커밋으로 가져와 설치한 Chromium에서 실행하고 전체 실측 JSON을 아티팩트로 남긴다.

## 결과 확정 요건

아직 **첫 CI의 두 번째 Prestige 도달 결과를 확인하기 전**이므로 관측 이벤트 시각이나 2정책 간 우열을 선제적으로 보고하지 않는다. 첫 실행에서 오류나 부정확한 값이 발견되면 원본 함수·UI·캐시 순서를 확인한 다음 수정한다. 결과를 고정해 매 재실행 비교한 뒤에만 수치 보고와 병합을 진행한다.

특히 기존 [부분 VM](../games/shark/prestige-recovery-samples.json)의 첫 Prestige 3,052.4초 및 다음 1,238.3초는 **다른 s1 구매 정책·스케줄러·모델 범위**를 다루므로 이번 Chromium 실제 이벤트 시각으로 사용하지 않는다.

이 실험은 원본 사용자 인터페이스에 의해 실행되는 **가상 시간·고정 구매 정책의 정책 비교**다. 실제 사람이 사용하는 입력 빈도, 저장/오프라인 복귀, 전체 정책의 최적성, 두 번째 이후 여러 Prestige 및 Core 진입은 별도 증거가 필요하며 자동 밸런싱 적격은 false로 유지한다.
