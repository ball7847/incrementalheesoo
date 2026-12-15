# 2026-12-15 원본 자동화 시계·복합 성장 엔진: 개발 인수인계 (#202~#208)

기존 [제품 목표](whole-game-growth-design-objectives.md), [P1~P9 진행](hybrid-structure-engine-handover-20261215.md), [로드맵](../ROADMAP.md)을 먼저 읽는다. PR 상태는 GitHub **현재 HEAD/CI**에서 확인해야 한다. 이 문서는 코드 작업 범위·중요 원본 규칙·현재까지 못 한 검증을 설명한다.

## 구현 항목

| PR | 구현 | 검증 경계 |
|---|---|---|
| [#202](https://github.com/ball7847/incrementalheesoo/pull/202) | 기존 합성 자동화·마일스톤·유료 레이어·환생 **재화 상한** 사건 및 하이브리드 경계 | cap이 있는 고정생산 시뮬레이터, 실제 원본 6게임 전체 아님 |
| [#203](https://github.com/ball7847/incrementalheesoo/pull/203) | 비선형 생산 폴백 초안, 10/10 성공했지만 선행 #202 squash 병합 후 **브랜치 충돌**로 미병합·폐쇄 | 새 #206으로 옮겨 새 HEAD 재검증 |
| [#204](https://github.com/ball7847/incrementalheesoo/pull/204) | **원본 Shark calc.js의 자동화 clock 구문**을 고정SHA 원본 VM에서 6개 대표 입력으로 직접 실행·검증 | source clock 구문만, 원본 game 전체 calc 아님 |
| [#205](https://github.com/ball7847/incrementalheesoo/pull/205) | 원본 자동화 23개 간격·타이머 변화를 별도 Python binary64 재생도구로 제공 | 원본 전체 VM 재실행 아닌 공식 재생 |
| [#206](https://github.com/ball7847/incrementalheesoo/pull/206) | #202 기반 깨끗한 main 브랜치에서 잔액 의존 생산·소프트캡의 **고정 틱 안전 폴백** | 비선형 고속 점프는 미지원, 원본 전체 패리티 미인증 |
| [#207](https://github.com/ball7847/incrementalheesoo/pull/207) | 자동화 실행 건수를 실제 사람이 절약한 클릭 수로 오인하던 지표 교정 | 수동 절감량은 실제 비교 관측 전 null |
| [#208](https://github.com/ball7847/incrementalheesoo/pull/208) | 원본 Shark **shark/su** 자동화 발동 간격의 레벨 일괄 구매: 마지막 티어 비용만 차감 | 23종 중 두 비용 곡선만 모델링, float/log 경계·첫 구매시각 미인증 |

## 마이닝으로 발견한 매우 중요한 원본 규칙

원본 Shark 커밋 `7c4003568bc62e070cb35e612674efce9ee2ef90`의 `js/features/automation.js`, `js/calc.js`를 SHA-256 검증한다. 원본 JavaScript 구조를 실제 VM에서 직접 실행한 `games/shark/automation-clock-source-probe.cjs` 테스트가 증거다.

1. 원본 자동화는 `player.auto[id] = [interval_speed_level, toggle_enabled]` 두 상태를 분리한다. `buyAutomation`은 자동화를 **처음 구매해 자동행동을 열어주는 함수가 아니라 발동 주기를 단축하는 업그레이드**다. 토글 `toggleAutomation`은 별도다.
2. 원본 `calc(dt)` 한 번 호출에서 시계는 `t = auto_time[id] + dt`; `t >= s`이면 `t %= s` 후 `trigger()`를 **딱 한 번** 실행한다. `while`이 아니므로 긴 오프라인 단위의 큰 `dt`에서도 그 `calc` 호출에 여러 번 반복 자동실행하지 않는다. 잔여 시간은 보존된다.
3. 자동화 OFF나 `unl()` 조건이 false가 되면 타이머=0. `player.omni.god`가 true이면 자동화 시계 루프를 아예 건너뛰므로 그 호출에서는 타이머가 유지된다.
4. `s = max(1/30초, interval_base × reduction ** speed_level)`이며, 초기 상태 23개 자동화 `unl()` 결과 false. **원본 자동화 최초 실제 해금 시각·토글 시각·구매 시각·실제 작동 시각**의 전체 일지는 없다.
5. 자동화 speed-level의 일괄 구입은 산술합이 아닌 **마지막 레벨 비용**만 차감하는 원본 동작이 있다. 제한적으로 확인된 두 곡선: shark `1000×3^level`, su `1000×2^level`; 둘 다 prestige 재화를 사용한다.

기존 범용 `run_automation_lifecycle`은 유료 자동화 객체를 구매하고 정렬된 `next_due`에서 일반 생산기 구매를 반복하는 **가상 경제 모델**이다. 원본의 별도 토글/속도레벨/불균일 트리거/큰 dt 처리와는 다르므로 원본 Shark 자동화 23개를 그대로 옮겼다고 판단하면 안 된다.

## 현재 가능한 기능

- 합성 경제의 마일스톤·레이어·자동화·수동 구매·예약 환생·조건부 보존·하드캡을 실행한다.
- 일정 생산 구간은 사건 경계까지 점프하고, 수동 클릭·자동화·리셋·조건 변화·cap·대표 체크포인트에서 정밀 재평가한다.
- 잔액 의존 생산·소프트캡 등은 **실제 고정 틱으로 돌아가** 정확하게 처리 가능한 구간만 수행한다. 사용자가 원한 '모든 원본 구매시각 전수 기록' 방식은 채택하지 않는다.
- JSON 입력/출력, 체크포인트와 오프라인 HTML 뷰어, 합성 장기 게임시간 실측 및 네 정책 비교가 있다.

## 여전히 반드시 남겨야 하는 미확인 범위

- 기존 원본 인벤토리 **247기록/170관계는 원본 규칙 전체가 실행된다는 뜻이 아님**. 원본 전체 6게임 동등성 **0**, 엄격 자동 밸런스 적격 **0**. 기존 제한 E4/M3 두 구간은 별도.
- 사용자가 Shark 첫 엔딩에 걸린 **28일은 현실 경과시간이며 비최적 플레이**. 가상 28게임일로 역산하거나 원본 최적값으로 사용 금지.
- Shark의 원본 23개 자동화 첫 해금/실제 사용 시각과 오프라인 `calc(dt)` 호출 패턴, 리셋 후 토글·속도 유지 및 경제적 trigger 효과는 아직 연결되지 않았다.
- TPT의 28 doReset 직접호출과 31 layerShown 표시 판정은 수치 엔진의 전게임 보존/해금 인증과 별개. CE Quantum capacity 점유 비용과 잔액 차감 비용은 분리. DD/IMR/AD 자료도 대표 원본 사건 비교가 추가로 필요.
- 범용 모델의 고정틱 안전 폴백과 **원본 수치 정밀도 비트 패리티**도 다른 검증이다. JavaScript double/Break Eternity Decimal과 Python Decimal 정밀도를 구분한다.

## 후속 개발 순서

1. 최신 #207/#208 전체 CI 10종 및 PR 병합 가능 상태를 확인하고 성공한 변경만 병합. #203은 충돌 때문에 폐쇄, #206 성공 병합을 기준으로 한다.
2. P1 Shark 원본 초기 오토2종 **unlock→speed upgrade→toggle→clock tick→trigger**의 단계별 실제 보존/경제 상태 변화를 원본 고정 SHA의 대표 정규 상태로 확인한다. 호출주기·오프라인 정책까지 포함한다. 23종의 미확인 특수 trigger는 임의 구매행동으로 변환하지 않는다.
3. P2 원본에서 확인된 source cost/clock/activation 계층만 별도의 source-tagged 기계 상태 타입으로 구현하고, 일반 합성 구매 자동화와 **동등한 개념으로 섞지 않는다**.
4. P3 원본 동적 비선형·소프트캡·하드캡/오프라인/연쇄 초기화에서 안전한 구간만 이벤트점프, 나머지 정확한 fallback. 매 대표 사건의 동작·잔액·레벨·조건과 원본 함수 호출을 대조한다.
5. P4~P9 네 정책 비교와 2차원 신규 설계의 A/B/C 파라미터 탐색을 첫 자동화/레이어/환생 반복 주기로 확장하고 체크포인트 UI로 연결한다. 인간 수동 조작시간과 클릭 절감값은 관측 전 null.

## 실행 커맨드

```sh
python -m unittest discover -s tests -v
python -m unittest tests.test_composite_hardcap tests.test_structural_nonlinear_fallback -v
python -m balance.shark_source_clock_trace clock-input.json --output clock-output.json
python -m balance.shark_native_auto_speed_upgrade purchase-input.json --output speed-purchase.json
python tools/fetch_evidence.py shark --directory ../work
node games/shark/automation-clock-source-probe.cjs
```

각 명령이 속한 PR의 최신 HEAD 병합·검증 상태를 반드시 확인한 뒤 실행할 것. 원본 네트워크 소스 fetch는 SHA-256 검증과 함께 GitHub Actions를 우선한다.
