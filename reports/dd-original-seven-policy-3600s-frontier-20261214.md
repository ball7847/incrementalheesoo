# DodecaDragons 원본 3,600게임초 7개 투자 정책 파레토 비교

[재현 생성기](../growth-models/dd_native_seven_policy_frontier.py) · [고정 비교 JSON](../growth-models/dd-native-seven-policy-3600s-frontier.json) · [회귀 테스트](../tests/test_dd_native_seven_policy_frontier.py)

## 측정 계약

모든 정책은 공식 원본 SHA `0ed545495bc779077a41832b24b164e6d85eeaa1`에서 새 Chromium 게임 Gold0/Miner0/Dragon 미해금으로 시작해 **3,600 가상 게임초**를 관측했다. 원본 경제 tick(150ms/500ms)과 Gold 원본 HTML 클릭 1회/게임초가 공통이다. 각 정책의 Miner 구매량과 구매 명령 수는 서로 다르다. 공식 GitHub 고정 원본 중 배포본과 일치한 파일 20개, 불일치 2개(`index.html`, `scripts/script.js`)의 예외는 유지한다.

근거는 병합 완료한 원본 Chromium 실험 [광부1명·일괄](../games/dd/fresh-miner-comparison-3600s-summary.json), [개별 지속](../games/dd/fresh-miner-reinvest-3600s-summary.json), [1,200초에서 투자 중단](../games/dd/fresh-stop-reinvest-3600s-summary.json), [600·1,800·2,400초 중단](../games/dd/fresh-cutoff-sweep-3600s-summary.json)이다. **이번 파레토 분석 자체는 원본 게임을 재실행하지 않는다.**

## 고정 7정책 관측치

| 전략 | 첫 Dragon | 3,600초 Gold 잔액 | Gold/s | 광부 |
|---|---:|---:|---:|---:|
| 광부 1명만 | **120초** | 21,684.96 | 6.09 | 1 |
| 광부 일괄 지속 | 166초 | 36,149.31 | 564.89 | 93 |
| 광부 개별 지속 | 165초 | 36,824.34 | **564.92** | 93 |
| 600초 이후 저축 | 165초 | 1,026,940.98 | 376.61 | 62 |
| 1,200초 이후 저축 | 165초 | **1,045,567.13** | 455.58 | 75 |
| 1,800초 이후 저축 | 165초 | 890,289.25 | 498.10 | 82 |
| 2,400초 이후 저축 | 165초 | 631,640.84 | 528.47 | 87 |

## 파레토 목적에 따른 정책 평가

**목적 A: 3,600초 시점 보유 Gold 최대화 + 같은 시점 Gold/s 최대화.** 기록된 일곱 정책에서 지배되지 않는 경계는 `개별 지속`, `1,200초 후 저축`, `1,800초 후 저축`, `2,400초 후 저축` **4개**다. 600초 저축은 1,200초 저축 정책에 잔액과 Gold/s 모두 열등하다. 광부 일괄 지속은 개별 지속에 두 목표 모두 열등하다. 광부 1명 정책도 후발 전략들의 생산 및 종료 잔액이 높기 때문에 이 목적 A에서는 열등하다.

**목적 B: 첫 Dragon 해금 시간 최소화 + 종료 Gold 잔액 최대화 + Gold/s 최대화.** 120초에 Dragon을 해금한 광부 1명 정책이 다시 경계에 포함되어 **5개**다. 단기 콘텐츠 해금을 고려하면 잔액이 낮은 전략도 의미가 있다는 것을 정량적으로 보인다.

이 비교는 **관측된 7개 정책 집합에 한정**되며, Gold 생산의 총합·장기 투자회수·실제 사람 소요시간·다른 종료 시점의 최적 전략·Alchemy 후속 단계와 다르다. 동일 Gold 클릭 3,600회라는 공통 입력 외에 Miner 구매 호출 예산은 같지 않으므로 사용자 피로도까지 최적화하지 않았다. 원본 M2 수준·자동 밸런싱 적격0·기존 범위 제한 E4/M3 인증 2구간을 유지한다.

검증 명령: `python growth-models/dd_native_seven_policy_frontier.py --check` 및 `python -m unittest discover -s tests -p 'test_dd_native_seven_policy_frontier.py' -v`.
