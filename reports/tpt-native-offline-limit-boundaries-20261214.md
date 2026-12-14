# TPT 원본 오프라인 1시간 설정의 초/밀리초 상한 경계 실험

[원본 Chromium 실행 코드](../games/tpt/tpt-offline-limit-boundaries-browser.cjs) · [전용 CI](../.github/workflows/tpt-offline-limit-boundaries-browser.yml)

기존 [2시간 원본 저장·재접속](../games/tpt/tpt-offline-7200s-summary.json)에서 원본 공식 고정 SHA `cec9198c8ce9a5c6d107179871cbe84fab92ae0d`의 `offlineLimit: 1`(시간)인데도 초 단위 `offTime.remain=7200`이 인정된 것을 확인했다. 이번 실험은 **원본 코드 14파일 검증**, 최초 P/p11 실제 Vue 버튼, source 50ms 경제 루프 5초, `save()` localStorage, 페이지 reload를 그대로 재생하고 브라우저 Date.now만 이동시킨다. 게임 상태/세이브/재화는 직접 수정하지 않는다.

| 원본 정책 | 재접속 전 설정 | 브라우저 시계만 이동 |
|---|---|---:|
| enabled-1800s | offlineProd=true | 1,800초(30분) |
| enabled-3600s | offlineProd=true | 3,600초(1시간) |
| enabled-7200s | offlineProd=true | 7,200초(2시간) |
| enabled-3600000s | offlineProd=true | 3,600,000초(1,000시간) |
| enabled-3600001s | offlineProd=true | 3,600,001초(1,000시간+1초) |
| disabled-7200s | 원본 toggleOpt(false) | 7,200초 |

원본 [`js/utils.js` load()](https://github.com/jacorb90/Prestige-Tree/blob/cec9198c8ce9a5c6d107179871cbe84fab92ae0d/js/utils.js#L376-L379)는 복귀 경과를 `ms/1000`으로 **초 단위** 누적한다. 반면 [`js/game.js` 원본 gameLoop](https://github.com/jacorb90/Prestige-Tree/blob/cec9198c8ce9a5c6d107179871cbe84fab92ae0d/js/game.js#L397-L406)는 `offTime.remain > modInfo.offlineLimit * 3600000`으로 제한한다. 1시간의 실제 초(3600)와 코드 제한 비교 수(3,600,000) 차이가 1,000배이므로 이번 실험은 1000시간 경계 직전과 직후를 확인한다.

첫 경제 틱의 오프라인 소모는 `min(elapsed,3600000)×0.1` 초, 틱 이후 잔여 시간은 `min(elapsed,3600000)×0.9` 초라는 코드 기대를 각 원본 브라우저 실행으로 검증한다. 1,800/3,600/7,200초 및 offlineProd(false) 항목도 기존 동결 7,200초 정책과 일치해야 한다.

주의: 이는 기기에서 실제 1,000시간을 기다리는 시험이 아니다. 브라우저의 Date.now만 변경하며 원본 P/p11와 저장·재접속을 실제 실행하는 **시간 입력 경계 사례**다. 고정 원본과 배포 index.html 불일치 1건을 명시하고 M2 자료로 유지한다. 전체 게임·일반 사용자 경과시간·다른 업그레이드·오프라인 스펙 변경/자동 밸런싱 적격은 증명하지 않는다.
