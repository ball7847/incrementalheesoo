# Shark 공식 원본 세 번째 Prestige: p1 즉시 투자·Shard 저축 경로

## 첫 실행 검증 코드 오류와 수정

첫 [원본 브라우저 시도 CI #49230864058](https://github.com/ball7847/incrementalheesoo/actions/runs/49230864058)는 두 정책의 첫·둘째·셋째 환생 구간을 계산한 후 **두 번째 환생까지만 존재하는 기준 `actions.pre/post`와 새 `actions.third`를 포함한 전체 객체를 동일 비교하여 실패**했다. 이는 새 세 번째 환생 결과의 실패 판정이 아니며 **실제 시각은 해당 실패 로그에서 출력되지 않았으므로 확인 불가**다.

수정된 회귀에서는 기존 동결 자료와 `pre/post`만 비교하고, `third` 구매 기록은 별도로 저장한다. 또한 `buy-p1`과 `save-shard`는 GitHub Actions의 독립된 병렬 원본 실행으로 분리하고, **각 정책 계산 직후 로그와 아티팩트를 먼저 기록**하도록 했다. 최신 HEAD의 두 정책 전용 CI 및 전체 기존 회귀 성공 전까지 값을 확정하거나 병합하지 않는다.

## 검증 범위

공식 고정 GitHub 소스 SHA `7c4003568bc62e070cb35e612674efce9ee2ef90`의 HTML/JS 원본 56개 파일을 SHA-256 검증하고 **별도 새 Chromium 페이지 두 개**를 시작한다. 실험은 기존 [첫·둘째 Prestige 원본 동결](../games/shark/second-prestige-7200s-summary.json)의 수치와 상태를 재확인하면서 **세 번째 Prestige 가능/실제 버튼 리셋**을 추적한다.

- `buy-p1`: 첫 Prestige 직후 6,387.2게임초에 p1 Lv.1 구매. 기존 두 번째 UI 리셋 8,492.9게임초의 보유 p1 Lv.1을 유지. 두 번째 Shard를 즉시 지출하지 않고 일반 Shark/s1/s2/s3 구매를 이어간다.
- `save-shard`: 첫 Shard 저축. 기존 두 번째 UI 리셋 12,774.3게임초 후 Shard를 계속 저축하고 일반 Shark/s1/s2/s3 구매를 이어간다.
- 새 관측 상한: **두 번째 실제 UI 환생 직후부터 추가 7,200가상 게임초**. 이 기간 안에 세 번째 환생이 나오지 않으면 해당 사건은 `null` 및 관측 종료로 남긴다.
- 원본 30fps 경제 루프를 10Hz 스크립트로 호출하며 원본 실제 DOM 버튼/확인 팝업을 사용한다. 이는 **사람이 플레이한 실제 시간도 전 정책 최적값도 아니다**.

각 정책에서 실제 세 번째 Prestige UI 실행 이전 상태와 이후 Fish/누적 Fish/생산율/Shard/p1 레벨/타 업그레이드 리셋을 저장한다. 300게임초 단위의 정책별 중간 체크포인트와 구매 행동 횟수도 포함한다. **두 번째 환생 시각 또는 기존 120초·3,600초 체크포인트가 기존 동결과 다르면 CI 실패**다.

## 재현

전용 [Shark 세 번째 원본 CI](../.github/workflows/shark-third-prestige-pinned.yml)는 공식 소스 커밋을 클론하고 원본 Chromium으로 새로 실행한 뒤 `shark-third-prestige-browser-result.json`을 아티팩트로 업로드한다.

```sh
node games/shark/third-prestige-7200s-browser.cjs PINNED_SHARK_SOURCE_ROOT http://127.0.0.1:8765/
```

검사 완료 전에는 세 번째 Prestige 발생 시각·필요 시간·보상 액수를 추정하지 않는다. E4/M3 한정 인증 2구간의 증가를 주장하지 않으며, 세 번째 구간은 기존처럼 **M2 원본 브라우저 관측**으로 처리한다.
