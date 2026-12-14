# The Prestige Tree Rewritten 원본 오프라인 생산 단위·제한 검증

[원본 Chromium 실행 코드](../games/tpt/tpt-offline-7200s-browser.cjs) · [전용 원본 CI](../.github/workflows/tpt-offline-7200s-browser.yml)

공식 [TPT 고정 GitHub SHA](https://github.com/jacorb90/Prestige-Tree/tree/cec9198c8ce9a5c6d107179871cbe84fab92ae0d) 14파일 SHA를 재검증한다. 기존 원본/배포 `index.html` 1건 차이는 그대로 보존한다. 원본 Vue UI로 신규 플레이어가 첫 Prestige·p11 업그레이드를 구매하고, 50ms 경제 루프를 5게임초 실행한 뒤 **공식 `save()`를 localStorage로 실행**한다. 실제 원본 페이지를 reload하고 시스템 `Date.now`에만 7,200,000ms 차이를 부여한다. 게임 플레이어, 세이브 JSON, 생산량, 업그레이드, 시간 누적 필드 등은 임의 주입하지 않는다.

| 정책 | 오프라인 설정 | 원본 조작 |
|---|---|---|
| offline-enabled | 기본값 true | 공식 UI 첫 P/p11 → save() → 원본 reload → 7,200초 외출 시계 진행 → 50ms 원본 경제 콜백 |
| offline-disabled | 게임 자체 toggleOpt('offlineProd')로 false | 동일 원본 UI 및 저장·시계 과정 |

## 소스 수준 문제 가설

공식 `js/mod.js`는 `offlineLimit: 1`(시간)을 지정한다. `js/utils.js`의 `load()`는 오프라인 시간을 `(Date.now() - player.time)/1000`으로 **초 단위** 저장한다. 그러나 `js/game.js`의 경제 루프 제한에서는 `offTime.remain > modInfo.offlineLimit * 3600000`을 비교한다. 1시간 제한이 초 단위라면 `3600`이 맞지만 현재 코드는 `3,600,000` 기준을 쓴다.

- [원본 utils.js load() 376~379행](https://github.com/jacorb90/Prestige-Tree/blob/cec9198c8ce9a5c6d107179871cbe84fab92ae0d/js/utils.js#L376-L379)
- [원본 game.js loop() 397~406행](https://github.com/jacorb90/Prestige-Tree/blob/cec9198c8ce9a5c6d107179871cbe84fab92ae0d/js/game.js#L397-L406)
- [원본 mod.js offlineLimit](https://github.com/jacorb90/Prestige-Tree/blob/cec9198c8ce9a5c6d107179871cbe84fab92ae0d/js/mod.js)

이 분석은 **원본 코드 단위 비교에서 도출한 검증 가설**이다. Chromium 실행 전에 실제 오프라인 생산이 7200초로 인정된다는 결론을 확정하지 않는다. 실제 원본 UI 저장·reload에 의해 2시간 외출 시점에 `offTime.remain`이 1시간을 넘고, 오프라인 사용 설정에 따라 첫 복귀 경제틱의 Points 값이 달라지는지 확인한다.

## 검증 한계

본 실험은 진짜 2시간을 기다리는 것이 아니라 브라우저의 `Date.now`만 7200초 이동시키는 테스트 시나리오다. 이것은 현실 사람이 2시간 동안 꺼둔 결과/실제 기기 백그라운드 탭 동작과 동등하다는 뜻이 아니다. 원본 게임 저장·로드와 게임 루프를 사용하지만 시간 가상화라는 조건이 있어 기존 E4/M3 인증 2구간에 편입하지 않으며 M2 조사 자료로만 보존한다. 자동 밸런싱 적격0 유지.

## 원본 Chromium 저장·재접속에서 실제 확인

[최초 성공한 원본 Vue CI](https://github.com/ball7847/incrementalheesoo/actions/runs/49201325421)에서 두 신선한 게임 정책 모두 원본 UI 첫 Prestige→p11 구매→5초 원본 루프→`save()`→실제 페이지 reload를 재생했다. 게임 플레이어·저장 상태를 조작하지 않고 **브라우저 시계만 7,200초** 이동했다. [원본 관측 고정 JSON](../games/tpt/tpt-offline-7200s-summary.json)과 [재현 테스트](../tests/test_tpt_native_offline_7200s.py)를 추가한다.

| 결과 | 원본 offlineProd=true | 원본 toggleOpt(false) |
|---|---:|---:|
| 재접속 전 저장 Points | 5.00 | 5.00 |
| 원본 설정 offlineLimit | 1시간 | 1시간 |
| 재접속 직후 offTime.remain | **7,200초** | null |
| 첫 50ms 원본 경제틱 이후 offTime.remain | 6,480초 | null |
| 첫 50ms 경제틱 이후 Points | **725.05** | 5.05 |

원본 `load()`는 7,200초를 재접속 직후 오프라인 남은 시간으로 저장했고, `game.js` 경제틱에서는 첫 틱에 **720초(7,200/10)**를 소모해 `Points 5+720+0.05=725.05`로 성장했다. 원래 설정된 1시간(3,600초)을 초과한 상태였다. 이는 공식 소스의 초/밀리초 단위 불일치 가설을 실제 `save/load/gameLoop` 경로에서 재현한 증거다.

주의: 이는 TPT 고정 원본의 **단일 2시간 이탈 사례**에 대한 단위 오류 확인이다. 실제 인간 2시간 대기 실험이 아니고, 모든 save 버전·오프라인 제한 설정·프레스티지 단계·배포 index.html 차이의 영향 범위까지 전부 검증한 것은 아니다. 그러므로 기존 독립 E4/M3 구간을 추가한 것으로 계산하지 않고 자동 밸런싱 적격도 0으로 유지한다.
