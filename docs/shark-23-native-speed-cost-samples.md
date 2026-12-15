# Shark Incremental 23개 원본 자동화 속도 비용 곡선의 대표 원본 함수 샘플

원본 고정 커밋 `7c4003568bc62e070cb35e612674efce9ee2ef90`의 `js/features/automation.js`를 로드하는 기존 `games/shark-imr.cjs` 원본 VM에서 **23개 모든 자동화의 `cost(level)` 함수를 직접 실행**한다.

각 자동화에 대해 4개 레벨 `0,1,floor(max_level/2),max_level-1`에서 원본 반환 Decimal 문자열을 기록해 `games/shark/automation-interval-samples.json`의 첫 비용/소비 재화/최대 속도레벨/ID와 일치하는지 검사한다. 총 원본 비용 함수 호출 **23×4=92건**. 이 비용은 원본 자동화 속도 레벨의 가격이며 자동화의 실제 자동동작 구매 비용과 구분한다.

원본 source 실행 범위:
- SHA-256: `js/features/automation.js = b50cb7bc3628b409c95c92536f0c12aff324aa1b54baade4d7b08b9093486a7b`.
- 초기 speed-level 0 / 초기 ON 토글 false 검증.
- source ID 23개, 최초 비용/구매 가능 마지막 레벨을 검증. 복잡한 로그비용/초거듭제곱의 문자열 표본은 원본 자료 그대로 기록하며 Python Decimal로 임의 변환하지 않는다.
- 초기 두 자동화 shark/su의 1레벨 비용은 각각 3,000/2,000 prestige. 두 실제 일괄 구매의 특정 경계는 기존 `automation-purchase-regression.cjs`에서 별도로 검증한다.

이 표본이 23개 자동화 모두의 실제 **소스 함수 비용**을 일부 레벨에서 확인했다는 뜻은 맞지만, 모든 가격 레벨·일괄 구매 경계·플레이 내 최초 구매가능 시각·전후 게임상태·자동행동 효과를 검증했다는 뜻은 아니다. 21개 나머지 자동화의 비용곡선을 전체 일반식으로 번역하거나 새 게임 수치로 채택하지 않는다. 원본 6게임 전체 패리티/엄격 자동 밸런스 적격0은 변경되지 않는다.

실행: `python tools/fetch_evidence.py shark --directory ../work` 다음 `node games/shark/automation-speed-cost-curve-probe.cjs`. CI에서는 `--check` 옵션으로 전체 기존 원본 회귀 검사의 일부로 수행한다.
