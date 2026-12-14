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

## 최초 공식 원본 Chromium 성공 관측

[성공한 원본 CI](https://github.com/ball7847/incrementalheesoo/actions/runs/49197877235)가 신선한 게임에서 두 독립 정책을 실행해 600초 기준선/3,600초 무구매 저축 기준선 재현을 통과했다. Fire 관련 원본 HTML `onclick`을 직접 누르고, Alchemy Gold2,000만 문턱 및 원본 버튼으로 해금 단계가 3으로 증가하는 것까지 관측했다. [원본 고정 60개 120초 체크포인트](../games/dd/fresh-fire-alchemy-3600s-summary.json)는 이후 원본 재실행 CI의 회귀 기준이다.

| 항목 | 600초 이후 저축 | 600초 이후 Fire 투자 |
|---|---:|---:|
| 원본 첫 Dragon 해금 | 165초 | 165초 |
| Fire 업그레이드 해금 | 미구매 | **601초** |
| 최초 Gold2,000만 도달 | 미관측 | **2,719초** |
| 실제 Alchemy DOM 해금 | 없음 | **2,719초** |
| Fire 업그레이드 1~5 구매 | 0·0·0·0·0 | **8·8·8·8·7** |
| 3,600초 Gold | 1,026,940.977335 | **41,481,307.652840** |
| Gold/s | 376.611464 | **47,152.623868** |
| Gold/클릭 | 1 | **892.443777** |
| 최종 unlocks | 1 | **3** |

Fire 투자 정책의 3,600초 보유 Gold는 저축 대조군보다 `41,481,307.65283975 / 1,026,940.9773352992 = 40.39308`배, Gold/s는 `47,152.62386827688 / 376.611464054212 = 125.20231`배다. Alchemy 실제 구매에 **Gold 2,000만을 지출한 뒤에도** 남은 잔액이라는 점을 분명히 한다. 이것은 600초까지만 광부를 구매하고 Fire 업그레이드를 각 최대 8회 선택한 **특정 정책 실험**으로, 무한정 투자했을 때의 글로벌 최대 효율과는 다른 결론이다.

이번 실험의 가장 강한 증거는 Alchemy 해금의 **사건 발생과 시각**이다. 사용자의 실제 플레이 시간·추가 UI 탭 조작·Platinum 변환 및 이후 자원 성장·저장/오프라인까지 검증한 것은 아니므로 M2와 자동 밸런스 적격0은 유지한다.
