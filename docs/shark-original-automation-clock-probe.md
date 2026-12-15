# Shark Incremental 원본 자동화 시계 직접 실행: 원본 source fragment × VM

고정 원본 커밋 `7c4003568bc62e070cb35e612674efce9ee2ef90`의 `js/calc.js`에서 자동화의 전체 루프 구문을 **문자열 그대로 추출**하고, 원본 `js/features/automation.js` 및 초기 플레이어 상태가 로드된 VM에서 해당 구문만 직접 실행한다. 두 파일은 `sources/deployment-evidence.json`의 SHA-256 검증을 통과해야 한다.

- 시간 누적: `t = auto_time[i] + dt`.
- 주기: `s = max(1/FPS, initial_interval * reduction ** purchased_level)`.
- `t >= s`이면 `t %= s` 후 `v.trigger()`를 **1회 호출**한다. 한 번의 `calc(dt)`에 매우 긴 `dt`가 들어와도 원본 구문에서 반복 호출하지 않는다.
- `player.auto[id][1]`이 false거나 `AUTOMATION[id].unl()`이 false이면 `auto_time[id]=0`으로 초기화한다.
- `player.omni.god`가 true일 때는 루프 전체를 건너뛰므로 `auto_time`이 그 틱에 감소·초기화되지 않는다.
- 토글에 의한 실행 여부와 속도 강화 레벨은 **서로 다른 상태**다. 원본에서 자동화 속도를 구매하는 비용은 해당 자동화의 자동행동 비용과 혼동해서는 안 된다.

테스트는 정상 0.5+0.6초, 과도하게 긴 2.6초 입력, 비활성→재활성, 해금조건 상실→복귀, 1레벨 구입 후 0.9초 주기, `omni.god` 일시 정지 등 6개 시나리오에서 추출된 **원본 시계 코드 구간**의 타이머와 trigger 호출 횟수를 비교한다. 자동화가 실제로 구매하는 강화/원본 게임 재화의 변경까지는 시험하지 않는다(트리거는 카운터로 대체).

이 테스트가 검증한 것은 **원본 자동화 시계 구문**의 단위 동작이다. 원본 `calc(dt)` 전체 부수효과, 오프라인 타이머 처리, 정상 플레이 도달 상태, 최초 자동화 해금·구매·활성시각, 엔딩 28일 등은 검증하지 않는다. 기존 범용 `run_automation_lifecycle`은 틱 정렬 가상 시간에서 다른 `next_due` 처리 방식을 사용하므로 Shark 원본과 같은 방식이라는 인증이 아니다. 원본 시계 차이를 해결하기 전에는 Shark 전체 오토모드 시뮬레이션 적격으로 올리지 않는다.

실행: `python tools/fetch_evidence.py shark --directory ../work`, `node games/shark/automation-clock-source-probe.cjs`. 이 명령은 GitHub Actions의 `source-and-runtime (shark)`에도 포함된다. 전체 CI 통과 후 병합.
