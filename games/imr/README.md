# Incremental Mass Rewritten

분석 기준은 기존 배포 대조에서 확인한 `be018c7d0864c3a9710724ee287075b9a479a822`다. 공개 HTML의 동일 사이트 JavaScript를 고정 SHA-256과 대조한 뒤 Node VM에 HTML 순서대로 로드했다. Iconify 렌더링 라이브러리는 제외하고 UI 호출은 기록용 스텁으로 연결했다. [공식 배포](https://mrredshark77.github.io/incremental-mass-rewritten/) · [고정 소스](https://github.com/MrRedShark77/incremental-mass-rewritten/tree/be018c7d0864c3a9710724ee287075b9a479a822)

## 조사 자료

- `inventory.json`의 후보는 등록 객체의 own property다. 원시값, Decimal 값, 배열 구조, 접근자와 함수 여부를 기록한다. 같은 시스템이 `UPGS.mass`와 `BUILDINGS_DATA`에 별도로 등록되거나 스케일 시작값과 강도가 서로 다른 객체에 선언되므로 후보 수에서 의미상 전체 콘텐츠 수를 계산할 수 없다.
- `records.json`은 Mass 시설 비용과 역산, 구매 차감, Rank 요구량과 스케일, Rage Power 초기 보상, overflow의 실행 대조 결과다. 검증 케이스별 적용 범위는 `data.domain`과 `data.order`에 기록했다.
- `simulation.json`은 초기 저장에서 오프라인 진행 없이 60초 동안 20Hz 고정 틱을 적용해 관측한 궤적이다. UI와 타이머 입력은 스텁이며, 배포 게임의 `updateTemp`, `calc`, `RANKS.reset`, `BUILDINGS.buy`를 호출했다. 1~3회 구매에 한정된 정책과 방치 정책을 비교한다.

## 시스템 관계와 수치 특징

- Mass는 Rank 진입의 입력이자 Muscler 구매 재화다. 기본 상태에서 Rank는 Mass와 Mass 건물을 초기화한다. Tier는 Rank를 0으로 만들고 Rank 초기화를 호출한다. 이어서 Tetr → Tier, Pent → Tetr, Hex → Pent 순서로 재귀 초기화된다. Challenge 14 완료 또는 Infinity 상태 등 유지 예외가 있다. [Rank 초기화](https://mrredshark77.github.io/incremental-mass-rewritten/js/ranks.js)
- Rage Power의 일반 기준은 Mass `1e15`이며, 초기 모델의 세제곱근 계산 뒤 내림한다. 배포 Decimal은 Mass가 정확히 기준의 8배일 때 계산값 1을 반환했고, 8.1배에서 2를 반환했다. 따라서 경계 비교에는 같은 엔진을 써야 한다. [Rage Power 공식](https://mrredshark77.github.io/incremental-mass-rewritten/js/main.js)
- Muscler가 정확히 10 Mass인 상태에서 구매하면 레벨은 오르고 Mass는 유지된다. 원본은 허용 검사에 `≥`, 차감 검사에 엄격한 `>`를 사용한다. Buy Max의 차감 후보는 마지막 도달 레벨의 가격이며, 개별 구매 비용을 합산한 값과 다를 수 있다. [구매 경로](https://mrredshark77.github.io/incremental-mass-rewritten/js/buildings.js)
- 성장 속도는 방치 정책에서 약 120 Mass/60초다. 첫 Rank 및 Muscler 3회 정책은 첫 Rank가 5.05초, 첫 Muscler가 15.05초였으며 60초에 약 119.7 Mass와 초당 생산량 4를 기록했다. 이 결과는 정책과 시점 선택의 영향이며 실제 플레이 시간 표본은 확보 범위 밖이다.

## 검증 및 미해결 범위

저장소 루트에서 `node games/imr/analyze.cjs`를 실행해 스냅샷, 대조 수식, 궤적을 다시 확인할 수 있다. `--write`는 관측 기준에 맞는 JSON을 다시 생성한다. 기본 캐시는 인접한 `../work`다. 캐시가 없으면 `python tools/fetch_evidence.py imr`로 기준 해시와 일치하는 배포 파일을 다시 확보할 수 있다.

동적 콘텐츠 등록, 레지스트리 중복 제거, UI와의 전수 대조, Infinity 이후 효과 순서, 오프라인 설정의 저장 및 재개 실제 동작, 장기 성장과 다중 변수 민감도는 검증을 이어갈 범위다.

## Rank→Muscler 90초 원본 VM 정책과 Mass 잔액 역전 (2026-12-11)

[원본 20fps 90초×5정책 실험](../../reports/imr-rank-muscler-90s-20261211.md) · [결과 고정 JSON](rank-muscler-investment-90s-samples.json) · `node games/imr/rank-muscler-investment-90s-probe.cjs --check`. 첫 Rank5.05초, 첫 Muscler15.05초, Lv.3 30.10초; Rank-only 대비 1회 투자 잔액 역전25.10초, 3회 투자 역전38.45초. 가상 매 틱 구매·전체 루프 미포함(M2).

## Rank/Muscler 원본 180초·7정책 확장 (2026-12-11)

[20Hz·180초 실제 원본 VM 7정책 보고서](../../reports/imr-rank-muscler-180s-20261211.md) · [원본 고정 JSON](rank-muscler-investment-180s-samples.json) · `node games/imr/rank-muscler-investment-180s-probe.cjs --check`. 기존 90초 5정책과 10초 간격 체크포인트·구매 이벤트 전체를 동등 비교하고 신규 Muscler 2/5회 투자 포함. 180초 Mass 잔액은 Rank-only174.95, 1회329.90, 2회472.30, 3회599.70, 5회788.125. 동일 초기 Rank의 제한적 M2이며 새 게임 모델/브라우저 정상 플레이 인증은 아님.

## 동일 Rank 이후 목표 시각별 Muscler 최적 잔액 정책 (2026-12-11)

[90초 원본 20Hz 실험의 1초 관측 파생 정책 경계](../../reports/imr-muscler-horizon-frontier-20261211.md) · [재현 JSON](muscler-horizon-frontier.json) · `node games/imr/muscler-horizon-frontier.cjs --check`. 공통 첫 Rank5.05초 조건에서 목표 시각 1~25초는 미구매, 26~45초는 1회, 46~90초는 3회가 같은 시각의 Mass 잔액 최대. 단순 재분석이며 원본 게임 새 실행/M3/자동 밸런싱 승격 아님.


## Muscler 투자 5개 정책의 20Hz 정확 잔액 회수 (2026-12-11)

[20Hz 원본 180초×5정책의 10쌍 투자 잔액 회수 및 최고 정책 구간](../../reports/imr-muscler-20hz-payback-20261211.md) · [고정 JSON](muscler-20hz-payback-samples.json) · `node games/imr/muscler-20hz-payback-probe.cjs --check`. 최고 Mass 정책은 0회(0.05~25.05초)→1회(25.10~37.60)→2회(37.65~52.55)→3회(52.60~85.75)→5회(85.80~180). 5회 구매 완료 48.65초 이후 3회 대비 Mass 잔액 첫 추월은 85.80초. 기존 source checkpoint/이벤트 deepEqual 및 5×3600 original tick, 주입 Rank/quote 초기 상태 M2/브라우저 미검증.
