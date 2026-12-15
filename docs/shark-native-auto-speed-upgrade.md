# Shark 원본 자동화 속도 업그레이드(초기 2종) — 소스 근거 기반

Shark 고정 원본의 `buyAutomation(id)`은 **자동화를 구매·활성화하는 함수가 아니라 자동화의 발동 간격을 줄이는 업그레이드**다. `unl()` 조건이 참이고 재화를 지불하면 `player.auto[id][0]` 속도레벨을 증가시킨다. 켜기/끄기 토글은 `player.auto[id][1]`로 분리되어 있다.

이 구현은 원본에서 직접 확인한 **shark/su 두 자동화**의 비용 곡선만 대상으로 한다.

- shark: 첫 비용1000 prestige, 다음 단계 가격 `1000×3^level` (원본 파일 `js/features/automation.js`).
- su: 첫 비용1000 prestige, 다음 단계 가격 `1000×2^level`.
- 충분한 재화가 있으면 한 번에 복수 레벨을 구매할 수 있다. 이때 **모든 단계 비용의 합이 아니라 구매한 마지막 레벨에 해당하는 비용만** 소비한다. 이는 원본 `buyAutomation`·`bulk` 함수의 동작이다.
- 예시: shark 10000 보유 → 속도레벨3, 소모9000, 잔액1000. su 10000 보유 → 속도레벨4, 소모8000, 잔액2000.
- Python 구현은 가격 경계를 정확하게 비교하는 유한 정수 탐색이다. 원본 JS의 `log()` 역함수와 부동소수점 극경계까지 100% 같다고 주장하지 않는다.
- unlock 참거짓은 원본 원시 VM에서 관측하거나 사용자가 명시해야 한다. 가격만으로 실제 **최초 해금 시각·토글 ON·첫 발동 시간**을 추정하지 않는다.

원본 자동화 샘플 `games/shark/automation-interval-samples.json` (SHA pinned)과 고정 자동화 코드가 근거이며, 추가 비용 곡선 21종의 계수·로그 경계는 검증 없이 추가하지 않는다.

명령: `python -m balance.shark_native_auto_speed_upgrade input.json --output purchase.json`. 입력키는 `automation_id`, `balance`, `level`, `unlocked`이며 자동화 이름과 재화를 바꾸어 사용한다. 테스트: `python -m unittest tests.test_shark_native_auto_speed_upgrade -v`. 기존 고정 원본 VM의 직접 구매 검사는 `games/shark/automation-purchase-regression.cjs`에서 수행한다.

원본 게임 전체 패리티/엄격 자동 밸런스 적격 0은 불변.
