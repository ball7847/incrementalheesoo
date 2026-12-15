# Shark Incremental 고정 원본 23개 자동화 간격·첫 비용 — P1 계약

`python -m balance.shark_automation_intervals --output /tmp/shark-original-auto.json`

기존 `games/shark/automation-interval-probe.cjs`에서 원본 커밋 `7c4003568bc62e070cb35e612674efce9ee2ef90`의 자동화 레지스트리를 실행해 얻은 `automation-interval-samples.json`을 감사한다. `sources/deployment-evidence.json`의 기존 고정 소스 56개 파일 원본 커밋 기록과 일치하는지도 검사한다. 외부 웹 원본을 현재 다시 다운로드/실행하지 않는다.

- **23개 자동화**: 원본 식별자, 소비/요구 재화명, 첫 비용, 초기 간격, 단계별 간격 감소 인자, 업그레이드 최댓값, 1레벨 간격, 간격 최소값을 분리한다.
- 30FPS 기준 최소 간격: 약 `0.03333333333333333`초. 이는 원본 JS의 double 수치 샘플이며 범용 `Decimal` 엔진이 모든 활성화 시각을 동등하게 계산한다는 증거가 아니다.
- 모든 자동화는 원본 최초 상태에서 기본 해금 false로 관측되었다. **게임에서 자동화를 아예 사용할 수 없다는 뜻은 아니다.**
- 원본 첫 해금·구매·활성화·실제 작동시간은 증거가 없는 항목에 `null`로 둔다.
- 이 기록은 실제 원본 자동화 코드의 초기 레지스트리/간격 경계 관측이지만 자동화 23개의 게임 전 구간 발동 순서·오프라인·리셋 보존을 모두 인증한 것은 아니다.

향후 P1: 23개 중 실제 첫 단계 핵심 자동화부터 선행 마일스톤/재화·최초 구매가능/실구매·활성·주기/동작, 환생 보존 및 오프라인 발동을 **원본 함수·실행 결과**로 확인하고 범용 라이프사이클과 비교한다. 사용자 Shark 28일 현실 기록을 이 interval 값으로 전체 시뮬레이션해 최적화된 척하지 않는다.

검증: `python -m unittest tests.test_shark_automation_intervals -v`, 전체 CI.
