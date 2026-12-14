# DodecaDragons 공식 원본 Fire → Alchemy 진행 실험 (3,600게임초)

## 고정 소스·실험 범위

공식 [DodecaDragons GitHub 고정 소스](https://github.com/DemoninCG/DodecaDragons/tree/0ed545495bc779077a41832b24b164e6d85eeaa1) 원본 22파일을 SHA-256 대조한다. 이 중 공개 배포와 다른 두 파일(`index.html`, `scripts/script.js`)은 사전 등록된 해시 불일치로 유지한다. [원본 실행 스크립트](../games/dd/fresh-fire-alchemy-3600s-browser.cjs) · [CI](../.github/workflows/dd-fresh-fire-alchemy-3600s.yml).

- Gold0/Miner0/Dragon 미해금 신규 원본에서 시작한다. 매 게임초 Gold 원본 DOM 버튼 1회, 게임 경제 `updateSmall` 150ms 및 `updateLarge` 500ms를 가상 50ms 원본 틱으로 재생한다.
- **두 정책 모두 첫 600게임초** 원본 Gold→Miner 개별 재투자→Dragon 해금 경로를 재생한다. 기존 [600초 원본 동결](../games/dd/fresh-miner-dragon-600s-summary.json)의 모든 주요 지표와 같아야 한다.
- **저축 대조군**: 600초부터 다른 구매 없이 Gold 적립. 이미 [3600초 600초 종료 정책](../games/dd/fresh-cutoff-sweep-3600s-summary.json)과 최종 Gold·Miner/Fire 등 숫자가 일치해야 한다.
- **Fire 투자군**: 600초 이후 Gold5000 이상이면 `buyFireUpgrades()` 원본 HTML 클릭으로 Fire 업그레이드를 개방한다. 소스의 `fireUpgrade1~5` 원본 실제 버튼을 각 업그레이드당 8회 한도 내, Fire 재화가 충분할 때만 1회/게임초 구매한다. Gold가 **2,000만** 이상이 되면 실제 `unlockAlchemy()` 원본 버튼을 클릭한다. 도달하지 못하면 정확한 미관측으로 기록한다.

기계적으로 부여한 자원, 게임 상태 복사/치환, 조작된 해금 조건 없이 원본 버튼을 직접 호출한다. Fire 구매는 실제 버튼의 `onclick`을 거치지만 헤드리스 환경에서 사람이 모든 탭을 수동으로 열었다는 UI 접근성 증거는 아니다.

## 분석 질문

Fire 업그레이드 해금 시점, 첫 Fire 업그레이드 구매와 유형별 구매 수, 3600초 Gold·Gold/s·Gold/클릭·Fire, 최초 Alchemy 해금 가능/실제 구매 시각을 측정한다. Fire 업그레이드의 최대 효율이나 전역 최적 경로는 검증하지 않는다.

원본 코드는 `buyFireUpgrades()`에 Gold5000, `unlockAlchemy()`에 Gold20,000,000 문턱을 정의한다. 이 값은 **원본 소스 조건**이지 이번 정책에서 도달했다는 사전 결과가 아니다. 실제 CI 이전에는 Alchemy 도달 여부나 시각을 확정하지 않는다.

M2 원본 소스 제한 실험이며, 실제 인간 시간·저장/오프라인·이후 Platinum 변환/경제·전체 게임 인증·자동 밸런스 적격은 검증하지 않는다. 기존 범위 제한 E4/M3 2구간·엄격 자동 밸런스 적격0 유지.
