# TPT 첫 두 Prestige 원본 UI 성장 구간 — 범위 제한 E4/M3 검증

## 유효한 인증 범위

[공식 Prestige Tree 원본 고정 커밋](https://github.com/jacorb90/Prestige-Tree/tree/cec9198c8ce9a5c6d107179871cbe84fab92ae0d) 전체 Vue HTML과 원본 게임 JS를 새 Chromium 페이지에서 구동했다. 기본 Points10, Prestige Points0 상태부터 시작하여 P 트리 노드·첫 Prestige·Begin p11 강화·두 번째 Prestige를 **실제 원본 Vue 버튼으로 클릭**하고 리셋 후 자원을 확인했다.

동일 원본을 **별도 Chromium 페이지의 직접 원본 함수 호출**(`doReset('p')`, `buyUpg('p',11)`) 정책으로 독립 재실행해 원본 50ms 스케줄러 체크포인트를 비교했다. 모든 정책에서 누적 **47개 공통 체크포인트가 일치**했다. 가격·구매·생산·원본 `updateTemp()`→`gameLoop()`의 한 틱 캐시 지연과 두 번째 리셋의 P 지급·Points 초기화 전이를 대조했다.

[재실행 인증기](../growth-models/certify_tpt_two_prestige.cjs) · [기계 판독 E4/M3 인증 증거](../growth-models/tpt-scoped-two-prestige-m3-evidence.json) · [최초 원본 UI 인증 성공 CI](https://github.com/ball7847/incrementalheesoo/actions/runs/48808833335).

## 3개 독립 정책 관측

| 첫 Prestige | p11 원본 화면 구매 | 두 번째 Prestige 원본 화면 리셋 | 기존 원본 함수 참조와 일치한 체크포인트 |
|---|---:|---:|---:|
| 0초 | 즉시(0초) | **10.05초** | 10 |
| 0초 | 2초 지연 | **12.05초** | 12 |
| 0초 | 구매 안 함 | **25초 내 미도달(null)** | 25 |

모든 정책은 원본 게임의 초기 Points10에서 시작했다. p11 구매 정책에서는 첫 Prestige가 지급한 P1을 p11 비용으로 소비하고, 두 번째 Prestige가 다시 P1을 지급한 상태를 확인했다. 기존 축소 VM이 예측했던 10.00/12.00초와 달리 전체 원본 브라우저는 50ms 한 틱 뒤에 가능 조건을 갱신한다. 그 이유는 캐시 생성 `updateTemp`가 Points 증가 `gameLoop`보다 먼저 호출되는 원본 순서다.

## 매우 중요한 배포 원본 불일치

원본 GitHub 커밋과 공개 배포 웹 자산 중 확인한 14개 파일에서 **13개 SHA-256이 동일**, `index.html`은 다음처럼 다르다.

| 구분 | SHA-256 |
|---|---|
| 공개 배포에서 고정한 index.html | `7b9354798edd239ec7f9e0feae73cf0e630a98e5c537382c704bcedffd3f994c` |
| 공식 GitHub 고정 커밋의 index.html | `5264d5f5849befaaa4cccf1a5de4230a57934fd833dcdc1d2732ebda4bf7d4b4` |

이 E4/M3 판정은 **고정 공식 GitHub 원본 커밋의 UI/게임 엔진 경로**에 한정된다. 공개 배포 홈페이지의 HTML과 완전히 일치한다고 주장하지 않는다. 13개 기타 파일과 두 HTML의 해시 상태는 CI에서 매번 검사한다.

## 허용/금지 해석

- **허용**: 해당 고정 버전·3정책·50ms 원본 시계에 대한 첫 P→p11→두 번째 P의 목표 시각, p11 투자 연기 2초와 두 번째 P 도달 지연의 정량 비교, p11 미구매 기준선의 25초 미관측(null), UI 캐시 갱신 50ms 오차.
- **금지**: 실제 사람이 10.05초에 입력 완료한다는 주장, 공개 배포 전체 HTML 바이트 동일성, 모든 다른 계층·환생·업적·후기·저장/오프라인 효과, 임의 강화 정책 최적성, 게임 전체 E4/M3, 사용자 신규 게임에 원본 수치를 곧바로 적용.

자동 밸런싱 게이트는 별도다. `automatic_balance_ready=false`, `numeric_simulation_ready_for_user_game=false`를 유지하고, 기존 6게임·14레거시 구간·72정책·34정책 비교 건수에 중복 합산하지 않는다.

**판정 상태**: 최초 원본 양쪽 브라우저 및 47 체크포인트 인증이 성공했다. 엄격한 `--check` 재실행과 전체 PR CI가 성공해 `main`에 병합되기 전에는 공식 E4/M3 인증 건수에 추가하지 않는다.
