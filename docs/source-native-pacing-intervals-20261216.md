# 원본 소스 고정 정책별 대표 성장 이벤트 간격 감사

2026-12-16 기준. 이 보고서는 `growth-models/source-event-checkpoints.json`에 등록되어 있고 실제 SHA·값이 검증되는 원본 여섯 게임의 대표 사건만 사용한다. 전체 플레이나 실제 사람의 시간을 재현하는 분석이 아니다.

## 같은 원본·같은 정책·같은 시간축에서 계산 가능한 구간

| 게임 | 원본 자료의 동일 정책 사건 | 관측 시각 (소스 게임초) | 차이 (소스 게임초) |
|---|---|---|---|
| Shark Incremental | Shard 보유: 첫 Prestige → 두 번째 Prestige | 6,387.1 → 12,774.3 | **6,387.2** |
| Shark Incremental | p1 즉시 구매: 첫 Prestige → 첫 p1 구매 | 6,387.1 → 6,387.2 | **0.1** |
| Shark Incremental | p1 첫 구매 → 두 번째 Prestige 리셋 | 6,387.2 → 8,492.9 | **2,105.7** |
| The Prestige Tree | p11 2초 지연 구매 → 두 번째 Prestige 클릭 | 2 → 12.05 | **10.05** |
| DodecaDragons | 최초 Dragon → Fire 해금 | 165 → 601 | **436** |
| DodecaDragons | Fire 해금 → Dragon Stage 2 | 601 → 1,955 | **1,354** |
| DodecaDragons | Dragon Stage 2 → Alchemy 해금 | 1,955 → 2,250 | **295** |
| Incremental Mass Rewritten | 첫 Rank → 두 번째 Rank 도달 가능 | 5.1 → 100.05 | **94.95** |
| Incremental Mass Rewritten | 두 번째 Rank → 다음 Muscler 구매 | 100.05 → 180.05 | **80** |
| Calculator Evolution | Money 최초 양수 → 첫 2자리 숫자 | 2.013 → 3.993 | **1.980** |

The Prestige Tree의 다른 정책에서는 두 번째 Prestige 가능·클릭이 둘 다 10.05초, Incremental Mass Rewritten에서는 두 번째 Rank 도달 가능·실행이 둘 다 100.05초로 기록된다. **동일 시각 사건은 하나의 관측 묶음으로 처리하며 선후 순서 또는 실질 0초 경로를 추측하지 않는다.**

각 기록의 원본 JSON 파일명, Git blob SHA, 선언 정책 인덱스, 출처 특유의 타이머와 시작 기준은 `balance/source_native_progression_timelines.py`의 결과에 포함된다. **Shark의 정책 미지정 공통 최초 Prestige(6,387.1초)는 정책 1 전용 최초 p1 구매와 임의 연결하지 않는다.** 이번에 정책 0·1의 `firstReset` 필드를 별도로 출처 고정해 정책 안의 전후 간격만 합법적으로 추가 계산했다. `since_first_reset`과 `fresh_start` 기준 사건도 자동 합산하지 않는다.

## 제외·제약

- Antimatter Dimensions 최초 차원 구매 3건은 0회/1회 **횟수 관측**이므로 구매 시간이 아니다. 시각·시간 차이를 만들지 않는다.
- 서로 다른 게임의 30FPS, 50ms, 33ms, 500ms 등의 소스 시계는 같은 초 단위를 쓰더라도 **원본 동등성이나 현실시간을 의미하지 않는다**. 다른 게임 간 구간 차이를 직접 비교하거나 정규화하지 않는다.
- 게임 내 원본 함수 실행 또는 스크립트 입력 정책의 실제 관측이라도 브라우저 전체 정상 플레이, 모든 콘텐츠 진행, 최적 정책, 28일 현실 플레이시간 인증으로 격상하지 않는다.
- 개별 source fixture가 변경되면 고정 원본 SHA/값 검증에서 실패하여 기존 기록을 재사용하지 못한다.

이런 실제 원본 정책별 구간은 **신규 게임 설계 목표를 만들 때 참고 근거**일 뿐이며, 해당 게임의 규칙과 다른 가상 성장 경제의 목표시간으로 자동 복사하지 않는다.
