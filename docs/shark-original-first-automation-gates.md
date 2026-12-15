# Shark 원본 자동화 네 단계 — 주입 상태 경계

`node games/shark/original-first-automation-stage-gates.cjs`

고정 SHA의 원본 `js/features/automation.js` 및 `js/calc.js`를 VM으로 불러 실제 `buyAutomation`, `toggleAutomation`, `AUTOMATION.shark.unl`, `v.trigger()`와 실제 하위 `upgradeShark(true)`를 실행하는 **source-native 주입 상태 검증**이다. `sources/deployment-evidence.json`의 SHA-256과 어긋나면 실패한다.

- 실제 Chromium 첫 Prestige DOM 동결 전후 기록의 **feature=1, Prestige Shard=1**을 확인한다. 이 상태를 주입해 원본 자동화 구매 및 활성화가 잠겨 있음을 확인.
- 주입한 feature=1, Shard=1000에서도 구매 불가.
- 주입한 feature=2, Shard=999에서는 해금 조건만 충족하며 최초 비용 1000 미달로 구매 불가.
- 주입한 feature=2, Shard=1000에서는 자동화 속도 레벨 1 구매, Shard 0으로 차감. 구매 후 활성화 토글은 별도 작동.
- 주입한 feature=2, 충분한 Fish와 자동화 속도 레벨 1에서 **원본 calc 자동화 스케줄러 문장 1초 구간**을 실행해 원본 구매 함수가 실제로 Shark 레벨을 올리고 Fish를 소비하는지 검증.

마지막 1초는 **주입 상태에서 새롭게 시작한 원본 시계 구간**이지 첫 Prestige 이후 1초나 실제 플레이 최초 자동 실행 시간이라는 뜻이 아니다. 해당 코드는 전체 `calc` 실행이 아니라 원본 스케줄러 일부 원문을 호출한다. 모든 정상 플레이 해금/구매/활성/최초 실행 시각은 여전히 미확인이고, Shard=1000 도달 경로도 검증하지 않는다. 다른 22개 자동화의 전체 효과/시간 역시 검증하지 않는다.

CI: `.github/workflows/four-game-runtime.yml`의 Shark 원본 pinned-runtime job에서 SHA-256 확인 및 본 테스트가 통과해야 한다. 원본 전체 게임 인증·엄격 자동 밸런스 적격은 0 유지.

## 동결된 실제 실행 JSON

[SHA 고정 증거 JSON](../games/shark/original-first-automation-stage-gates-samples.json)은 PR #287의 **성공한 GitHub Actions Shark 원본 VM 실행 출력**에서 추출한 값이다. `node games/shark/original-first-automation-stage-gates.cjs --check`는 원본 런타임을 다시 실행한 결과 전체를 JSON과 깊은 일치로 대조한다. 정상 인간 플레이 최초 자동화 시각은 여전히 미관측이다.
