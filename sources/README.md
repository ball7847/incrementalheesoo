# 공식 배포 및 소스 조사

조사일은 2026-12-10 UTC다. 게임 HTML의 제목·본문과 스크립트 참조를 확인하고 GitHub REST의 저장소, 커밋, Git tree, 포크, 라이선스 응답을 조사했다. 직접 참조된 같은 사이트 JS와 진입 HTML의 Git blob SHA-1을 비교하고, 배포 응답의 SHA-256도 보존했다. 광고·분석 스크립트, 동적 청크, CSS, 이미지, 간접 참조는 표본 밖이다. 공식 패치와 저장소가 어긋나는 경우 배포 버전의 개별 파일 해시가 우선한다. 전체 콘텐츠 개수는 아직 집계하지 않았다.

## Antimatter Dimensions

- 실행은 [공식 웹 빌드](https://ivark.github.io/AntimatterDimensions/)에서 확인했다. 공식 Steam 배포 페이지는 Hevipelle과 팀을 개발자로 표기하며, 원본 GitHub 소유자는 IvarK다. [원본 소스](https://github.com/IvarK/AntimatterDimensionsSourceCode)와 [웹 배포 저장소](https://github.com/IvarK/AntimatterDimensions)가 분리되어 있다. [원본 포크 목록](https://github.com/IvarK/AntimatterDimensionsSourceCode/forks)과 기계 판독 인덱스에 비공식 사례를 기록했다. [공식 Steam 페이지](https://store.steampowered.com/app/1399720/Antimatter_Dimensions/)
- 배포 커밋 `6872931adbbfd33118a96a12d4d6d25ecd730013`에서 HTML과 두 JS 번들 3/3을 확인했다. 커밋 메시지는 원본 `0b70035ab849f3d79c3a873e94171c62b3d08cf5`를 지목한다. 별도로 조회한 소스 HEAD는 `5409e320cecef96a917cca1dfb68f1f183e499ca`였다. HEAD 대신 배포가 지목한 커밋을 분석한다. `version.txt`의 11.5는 소스와 웹에서 같은 JSON 값으로 확인되며 날짜 및 플랫폼 업데이트의 식별에는 커밋을 쓴다. [배포 커밋](https://github.com/IvarK/AntimatterDimensions/commit/6872931adbbfd33118a96a12d4d6d25ecd730013) · [버전 파일](https://ivark.github.io/AntimatterDimensions/version.txt)
- 원본은 MIT다. JavaScript와 Vue 2, Vue CLI/Webpack을 사용하며, 수치 엔진은 `break_infinity.js`다. 차원 생산 연쇄, Dimension Boost와 Galaxy, Infinity–Eternity–Reality, 챌린지, 연구, Glyph, Celestials, Autobuyers가 주요 조사 구간이다. `src/core/secret-formula`와 `src/core`에서 구조화된 레코드를 먼저 찾고, Vue 화면·루프·저장 이전·플랫폼 차이·이벤트 효과 순서는 코드와 실행으로 확인한다. 빌드 및 깊은 의존성으로 난이도는 매우 높다. [고정 소스](https://github.com/IvarK/AntimatterDimensionsSourceCode/tree/0b70035ab849f3d79c3a873e94171c62b3d08cf5) · [인게임 도움말](https://github.com/IvarK/AntimatterDimensionsSourceCode/blob/0b70035ab849f3d79c3a873e94171c62b3d08cf5/src/core/secret-formula/h2p.js)
- Steam 커뮤니티 가이드 목록과 Time Theorems 공략 본문에 접근했다. 제목이 오래된 정보일 수 있다고 명시하므로, 연구 경로의 검증 후보로만 활용한다. [Steam 가이드](https://steamcommunity.com/app/1399720/guides/) · [Time Theorems 공략](https://steamcommunity.com/sharedfiles/filedetails/?id=2963610414) · [미확인 위키 후보](https://antimatter-dimensions.fandom.com/wiki/Guide)

## Incremental Mass Rewritten

- 개발자는 MrRedShark77이다. 공식 Pages와 원본의 HTML 및 직접 참조 JS 46/46이 일치했다. 확인된 공개 표시 버전이 없어 `be018c7d0864c3a9710724ee287075b9a479a822`를 기준으로 사용한다. 해당 커밋은 LICENSE 삭제를 기록하며 현재 스냅샷에 프로젝트 재배포 허가가 확인되지 않았다. [공식 웹](https://mrredshark77.github.io/incremental-mass-rewritten/) · [고정 원본](https://github.com/MrRedShark77/incremental-mass-rewritten/tree/be018c7d0864c3a9710724ee287075b9a479a822) · [포크 목록](https://github.com/MrRedShark77/incremental-mass-rewritten/forks)
- 브라우저 JavaScript와 `break_eternity.js`를 사용한다. `saves.js`는 localStorage 저장과 20 FPS 루프를 등록한다. Mass, Ranks, 건물, Rage, Black Hole, Atom, Supernova, Quantum/Big Rip, Darkness, Infinity가 초기 인벤토리의 축이다. `elements.js`, `buildings.js`, `upgrades.js`, `challenges.js`, `scaling.js`, 계층별 디렉터리에서 선언형 목록을 추출할 수 있다. `tmp` 캐시, 복합 스케일·overflow 순서, 빅넘버 비교, 리셋 유지 예외는 수동 검증이 필요하다. 난이도는 매우 높다.
- 인게임 자원·툴팁 정의를 우선 사용한다. 공식 HTML이 Discord를 연결하나 게시물 본문은 확보하지 못했다. [자원 툴팁](https://mrredshark77.github.io/incremental-mass-rewritten/js/tooltip_res.js) · [공식 커뮤니티 링크](https://discord.gg/Ekp8FsSwzR) · [미확인 위키 후보](https://incremental-mass-rewritten.fandom.com/wiki/Incremental_Mass_Rewritten_Wiki)

## Shark Incremental

- 개발자는 MrRedShark77이다. 공식 Pages와 `7c4003568bc62e070cb35e612674efce9ee2ef90`의 HTML 및 직접 참조 JS 56/56이 일치했다. `VERSION=3`은 `save.js`의 이전 분기와 연결되는 저장 형식이다. 해당 HEAD는 LICENSE 삭제를 기록하며 프로젝트 재배포 허가는 확인되지 않았다. [공식 웹](https://mrredshark77.github.io/shark-incremental/) · [고정 원본](https://github.com/MrRedShark77/shark-incremental/tree/7c4003568bc62e070cb35e612674efce9ee2ef90) · [포크 목록](https://github.com/MrRedShark77/shark-incremental/forks)
- JavaScript와 `js/modules/break_eternity.js`를 사용한다. `load.js`가 30 FPS 루프를, `save.js`가 localStorage를 다룬다. Shark, Research, Explore, Core, Evolution, Cultivation, Forge, Particle Accelerator, Singularity, Solar System, Hadron, Omni와 Rebirth를 모듈에서 확인했다. `features/`, `modules/currency.js`, `modules/scalings.js`, `languages/lang-en.js`에서 ID·문구·정적 상수를 추출하고, 프레스티지 조합의 초기화, 오프라인·자동화 순서와 번역 대응은 수동 재현한다. 난이도는 높다. [배포 인게임 영문 설명](https://mrredshark77.github.io/shark-incremental/js/languages/lang-en.js) · [미확인 위키 후보](https://shark-incremental.fandom.com/wiki/Shark_Incremental_Wiki)

## The Prestige Tree

- 범위는 공식 웹이 자체 표기하는 Jacorb의 **Prestige Tree Rewritten 1.3.1**이다. 개발자가 별도로 보관한 이전 작품 Classic과 Condensed 개조판을 식별했다. [공식 웹](https://jacorb90.me/Prestige-Tree/) · [고정 원본](https://github.com/Jacorb90/Prestige-Tree/tree/cec9198c8ce9a5c6d107179871cbe84fab92ae0d) · [Classic](https://github.com/Jacorb90/Prestige-Tree-Classic) · [Condensed](https://github.com/unsoftcapped3/Prestige-Tree-Condensed)
- 같은 사이트 스크립트 13/13이 일치했다. HTML의 Discord 링크 프로토콜과 분석 태그가 달라 전체 표본은 13/14다. 저장소 README는 엔진인 The Modding Tree를 설명한다. GitHub는 라이선스를 NOASSERTION으로 표시하지만 고정 커밋의 엔진 및 게임 라이선스 파일 두 개는 각각 MIT다. [엔진 라이선스](https://github.com/Jacorb90/Prestige-Tree/blob/cec9198c8ce9a5c6d107179871cbe84fab92ae0d/LICENSE) · [게임 라이선스](https://github.com/Jacorb90/Prestige-Tree/blob/cec9198c8ce9a5c6d107179871cbe84fab92ae0d/Prestige-tree-license)
- JavaScript, Vue 2.6.12와 `break_eternity.js`를 사용한다. `layers.js`의 addLayer로 Prestige, Boosters, Generators 등 계층과 업그레이드·챌린지·마일스톤을 열거할 수 있다. `mod.js`는 오프라인 한도 1시간을 선언하며 `game.js`와 엔진 모듈이 틱·리셋을 담당한다. 동적 분기와 유지 목록, 계층 콜백 순서는 수동 검증한다. 난이도는 중간이다. [고정 엔진 문서](https://github.com/Jacorb90/Prestige-Tree/blob/cec9198c8ce9a5c6d107179871cbe84fab92ae0d/docs/%21general-info.md) · [인게임 도움말](https://jacorb90.me/Prestige-Tree/js/help.js) · [공식 변경 기록](https://jacorb90.me/Prestige-Tree/changelog.md) · [미확인 위키 후보](https://prestige-tree.fandom.com/wiki/Prestige_Tree_Wiki)

## DodecaDragons

- Demonin의 [공식 게임 목록](https://demonin.com/games/)에서 정확한 대소문자의 주소를 확인했다. 소문자 경로는 일반 사이트 홈 HTML을 반환했다. [공식 웹](https://demonin.com/games/dodecaDragons/) · [고정 원본](https://github.com/DemoninCG/DodecaDragons/tree/0ed545495bc779077a41832b24b164e6d85eeaa1) · [확인된 포크](https://github.com/gapples2/DodecaDragons)
- 공개 변경 기록의 최상단 버전은 1.0.0이다. 원본 커밋은 MIT이나 배포 표본은 20/22만 일치한다. 배포 `scripts/script.js:1532`에 해금 단계 12에서 Magic Score에 Indigo Sigils의 효과를 적용하는 분기가 추가되어 있다. HTML도 Holy Polyhedron 버튼 및 사이트 분석 태그에서 차이가 있다. 배포 파일 해시를 분석 기준으로 삼고 MIT 원본은 비교 자료로 사용한다. [배포 코드](https://demonin.com/games/dodecaDragons/scripts/script.js) · [공식 변경 기록](https://demonin.com/games/dodecaDragons/changelog.txt)
- JavaScript와 `break_eternity.js`를 사용한다. Gold, Dragon 단계, Fire, Magic/Challenges, Alchemy, Sigils, Holy Polyhedrons, Knowledge, Essence/Finality가 주요 조사 대상이다. `scripts/constants.js`와 기능별 스크립트, HTML ID에서 정적 정의를 추출한다. 중앙 `script.js`의 여러 타이머와 localStorage 저장, 긴 배율 사슬, 전역 상태 및 해금의 초기화 경계를 수동 확인한다. 난이도는 중간에서 높음이다. 공개 Save Bank의 단계별 항목을 확인했다. 개별 저장의 생성 버전과 호환성은 미검증이다. [공개 Save Bank](https://demonin.com/games/dodecaDragons/savebank.txt) · [미확인 위키 후보](https://dodecadragons.fandom.com/wiki/DodecaDragons_Wiki)

## Calculator Evolution

- Spotky1004의 GitHub Pages 주소는 개발자 도메인으로 이동한다. HTML 표시 1.1.37, Singularity JS 쿼리 1.1.37.1을 확인했다. `5915cc2917923b8c7c5e646c5304a7ae9db3379f`의 HTML과 직접 참조 JS 13/13이 일치했고 원본은 MIT다. [공식 웹](https://spotky1004.com/Calculator-Evolution/) · [고정 원본](https://github.com/spotky1004/Calculator-Evolution/tree/5915cc2917923b8c7c5e646c5304a7ae9db3379f) · [포크 목록](https://github.com/spotky1004/Calculator-Evolution/forks)
- JavaScript와 `decimal.js` 10.2.1을 사용한다. Game, Reboot, Quantum, Singularity, Infinity 및 Achievements가 초기 조사 단위다. `scripts/progress/`, `achievement.js`, `numberFunc.js`, `reset.js`가 추출 출발점이다. `loop.js`는 33ms 간격으로 게임 속도가 반영된 경과 시간으로 계산하며, `saveload.js`는 localStorage와 복구 슬롯을 관리한다. 비용 정의를 추출한 뒤 동적 저장 보정, 수치 정밀도, 경과 시간 처리와 리셋을 재현한다. 상대적으로 범위가 작아 첫 분석에 적합하다. [배포 루프](https://spotky1004.com/Calculator-Evolution/scripts/loop.js?ver=1.1.37) · [미확인 위키 후보](https://calculator-evolution.fandom.com/wiki/Calculator_Evolution_Wiki)

## 접근 제한과 범위

- 여섯 Fandom 후보 모두 이 환경에서 HTTP 402였다. Google 검색 시도는 429였고, Bing 응답에서 관련 결과를 검증하지 못했다. Reddit 공개 검색은 본문 확인이 안 되는 응답을 돌려줬으며 일부 경로는 로그인 화면으로 연결됐다. 커뮤니티의 주장이나 최신 공략을 데이터 근거로 올리지 않았다.
- GitHub의 latest release API는 원본 여섯 곳에서 404였다. 별도 과거 태그, 저장 파일의 내용, 계산기와 시뮬레이터는 아직 검증되지 않았다. YouTube 검색은 연결 경로에서 403이었다. 라이선스 표기는 조사한 소스 스냅샷 기준이다. 배포 전용 변경과 서드파티 라이브러리 및 에셋의 이용 조건은 별도 확인 대상이다.
