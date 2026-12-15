# IMR Rank 및 Mass 시설 자동화 원본 경계

원본 commit be018c7d0864c3a9710724ee287075b9a479a822. SHA 검증 boot를 재사용한다.

- js/ranks.js: Rank rp5, Tier rp6, Tetr atom5, Pent qol8 또는 Infinity; Hex autoUnl 자체는 true. 실제 콘텐츠 해금과 별도다.
- 초기화 면제는 Rank rp4, Tier bh4, Tetr qol5, Pent qol8, 공통 Challenge14 완료/Infinity 조건. RANKS.bulk는 일반 구매와 별도이며 하위 Rank 초기화가 재귀 호출된다.
- js/saves.js calc: Beyond Rank 해금 시 하위 4개 Rank 자동 실행 조건 우회. 일반 Rank 자동화는 autoUnl 및 auto_ranks 토글. 생산 이후 Rank, Prestige, Ascension, main upgrade 순으로 진행하며 BUILDINGS.tick은 이후 호출된다.
- js/buildings.js: 시설 자체 해금, 자동화 해금, 토글의 AND 조건에서 buy max 실행. Mass 시설 rp3 자동화, bh1 비용 면제. buy의 실제 차감은 엄격한 > 경계이며 마지막 bulk 레벨 비용만 사용한다.

신규 프로브는 주입 상태의 원본 Rank 자동화 해금 5조건, 실제 Rank bulk 초기화/보존 2조건, Mass 시설 자동 구매 5조건을 검증한다. 전체 calc, Beyond Rank 실제 도달, 후기 reset/저장/오프라인, 원본 정상 플레이 시간은 미검증. 자동 밸런스 자격을 승격하지 않는다.

재현: python tools/fetch_evidence.py imr --directory ../work; node games/imr/auto-rank-building-probe.cjs. CI 결과는 PR 참조.
