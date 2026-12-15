# P9 JSON 입력/출력 — 자동화·레이어·명시적 환생 통합 시나리오

실행 명령:

```sh
python -m balance.structural_scenario_cli balance/examples/automation-layer-prestige-scenario.json --output /tmp/structural-timeline.json
```

예제 파일에는 경제의 기본 재화 및 생산기/강화, 레이어·마일스톤·자동화, 환생 보존/초기화 행렬, 환생 실행 시각, 전체 게임시간·고정 틱이 **모두 명시**되어 있다.

산출물은 `event_timeline`(조건 해금·자동화 구매/활성/실행·예약 환생), `first_event_times_by_type`, 최종 상태와 반복 리셋 수, 자동화 시도·실행 건수를 포함한다. 게임시간은 Decimal 문자열로 출력하고 실제 유저 조작시간이나 현실 28일 경과시간으로 바꾸지 않는다.

**제약:** 이 CLI가 수행하는 것은 P2/P5/P6 합성 경제의 고정 틱 실행만이며, 현재 최대100,000틱. 원본 6게임의 복잡한 환생 수식, 계층 전이, 최적 플레이 정책, offline 통합이나 UI 전환은 아직 구현되지 않았다. 미지원 효과/조건은 모델 검증에서 거부한다. `source_game_parity_verified=false`, `automatic_balance_ready=false`를 유지한다. 실제 게임 원본에서 타임라인을 복구한다는 기능이 아니다.

가상 경제를 설계하며 자동화를 넣었을 때 **언제 해금/구매/활성화/실제 실행하는지**와 **명시적 리셋 후 다시 해금되는지**를 테스트할 수 있는 최소 입력 인터페이스다.

테스트: `python -m unittest tests.test_structural_scenario_cli -v`. 전체 Python 및 원본 회귀 CI 통과 후 병합.
