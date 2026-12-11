# DodecaDragons 웹 1.0.0 계열

분석 기준은 2026-12-10의 [공식 웹 배포](https://demonin.com/games/dodecaDragons/)와 [파일별 SHA-256](../../sources/deployment-evidence.json)이다. [비교한 원본 커밋](https://github.com/DemoninCG/DodecaDragons/tree/0ed545495bc779077a41832b24b164e6d85eeaa1)과 Magic Score 계산 일부가 다르다. 배포에는 해금 단계 12 이후 Indigo Sigils의 개수 (I)에 대해 Magic Score를 `(I+1)^4`배로 만드는 분기가 있다. 배포 코드의 해당 분기를 VM에서 추출 실행했으며, 점수 10과 Sigils 2로 단계 11의 10과 단계 12의 810을 확인했다. [Magic Score 계산](https://demonin.com/games/dodecaDragons/scripts/script.js)

## 발견 범위

[콘텐츠 후보](inventory.json) 820건에는 비용 테이블의 업그레이드 정의 141건, 보스·Hell 항목 21건, 업적 300건, 초기 저장 키와 시스템 함수 358건이 포함된다. 최초 키와 동작은 동일 시스템을 다른 관점에서 참조할 수 있으므로 이 수를 게임 전체 콘텐츠 수 또는 완료율로 사용하지 않는다. 함수 내부 상수와 동적 단계 전이를 전체 감사하기 전까지 전체 모집단은 미확정이다.

[검증 레코드](records.json) 13건 중 5건이 수학 공식이다. 여덟 원본 수치 검증으로 클리커·광부·Gold 생산, Indigo 효과, Finality Cube 획득을 검증했다. 모든 업적 보상 및 일괄 구매와 시그널 리셋 경로는 아직 검증하지 않았다.

## 초반 경제와 비용

| 단계 | 조건 및 지불량 |
|---|---:|
| 첫 Miner | Gold 20 |
| Dragon | Gold 200 |
| Fire 업그레이드 탭 | Gold 5,000 |
| Alchemy | Gold 20,000,000 |
| Magic | Gold 10¹⁵ |

Dragon은 Fire 자원과 연결된다. Gold 생산의 출발점은 `Miner × [1+2·log10(1+Fire/10)]`이며, 이후 구매·해금·챌린지 조건에 따라 배율과 지수가 더해진다. Alchemy의 Platinum 변환은 현재 Gold를 0으로 만들고 Platinum을 적립한다. Sigil 리셋은 색별 보상을 먼저 더하고 Magic을 리셋한다. Platinum과 Uranium 업그레이드, Magic Score는 리셋을 호출한 계층과 업적에 따라 조건부로 보존된다. [생산 루프](https://demonin.com/games/dodecaDragons/scripts/script.js) · [Alchemy](https://demonin.com/games/dodecaDragons/scripts/alchemy.js) · [Sigils](https://demonin.com/games/dodecaDragons/scripts/sigils.js)

광부 개별 비용은 각 항목에 내림을 적용한다. 일괄 계산은 내림 없는 기하급수로 가능 수량과 지불 총액을 계산한 뒤 다음 표시 비용을 내림한다. Gold 66을 주었을 때 개별 구매는 광부 3개, 일괄 구매는 2개였다. 비용 표시와 일괄 구매 공식을 동치로 가정한 최적화는 이 경계에서 경로를 바꾼다. [Gold 구매 함수](https://demonin.com/games/dodecaDragons/scripts/gold.js)

후기의 Finality Cube는 획득할 때 Gold를 차감하지 않는 임계값 생산시설이다. 다음 임계값은 현재 큐브 수 (n)에 대해 `10^(10^(7.5e9+2.5e9·n))`이다. `ee1.26e10` Gold에서는 개별 획득과 이중 로그 일괄 획득이 모두 3개였다. 이 테스트는 광부 일괄 구매 불일치와 별개다. [Finality Cube 구현](https://demonin.com/games/dodecaDragons/scripts/essence.js)

## 부분 시뮬레이션과 민감도

Gold·Miner만 포함한 온라인 모델이다. 수동 정책은 매초 1회 클릭하고 구매 가능한 이벤트마다 Miner 1개를 산다. 생산 적립 간격은 500ms, 같은 시각의 순서는 생산 → 클릭 → 구매다. 계산에 필요한 원본 생산율 캐시는 즉시 갱신되는 것으로 모형화했다. 실제 배포의 별도 150ms 갱신 루프와 타이머 스케줄은 제외했다.

| 조건 | 첫 Miner | 두 번째 | 세 번째 |
|---|---:|---:|---:|
| 기준 수동 정책 | 20초 | 31초 | 39초 |
| 초기 가격 10% 증가 | 22초 | 34초 | 43초 |
| 비용 증가 기수 1.10 → 1.21 | 20초 | 32초 | 42초 |
| 두 변경 동시 적용 | 22초 | 35초 | 46초 |
| 처음부터 방치 정책 | 60초 내 미도달 | 미도달 | 미도달 |

가격 10%와 기수 변화는 민감도 탐색용 실험 입력이다. 이 세 번의 구매에서는 동시 변경으로 세 번째 구매가 7초 지연됐으며 이는 각 변경의 지연 4초와 3초의 합과 일치한다. 다른 콘텐츠와 매개변수 범위에서도 가산적으로 설명된다는 근거는 확보되지 않았다.

```sh
python tools/fetch_evidence.py dd
node --expose-internals games/dd/source-audit.cjs
node --expose-internals games/dd/verify.cjs
node --expose-internals games/dd/simulate.cjs '{"strategy":"manual","costScale":1.1,"growthBase":1.21}'
node --expose-internals games/dd/test.cjs
```

소스 캐시는 형제 `work` 또는 `MINING_SOURCE_DIR`에 저장한다. 예를 들어 `scripts/script.js`는 `dd-live-scripts_script.js`다. 파일은 기존 출처 해시로 확인되며 원본 전체 코드는 이 저장소에 포함되지 않는다.

## Miner 개별/최대 구매 확장 비교

[Gold 0~2,000 / 6,003개 시작 상태의 결과](../../reports/dd-miner-bulk-expanded-20261210.md) · [Gold 501~2,000 추가 4,500상태](miner-bulk-extended-summary.json). 조건별 불일치 합계는 140·161·202개다. `node --expose-internals games/dd/miner-bulk-extended.cjs --check`로 고정 원본 실행을 대조한다. 나머지 경제·실제 플레이 시간은 이 테스트에 포함하지 않는다.

## 300초 구매 전략별 시간 궤적

[정책별 비교](../../reports/dd-native-time-policy-20261210.md) · [고정 원본 함수 궤적](native-time-policy-samples.json). 초기 Gold 0, Fire 0, 0.5초 생산, 1초당 클릭, 틱당 native single/bulk/none 구매에 대한 Platinum index3 0·1·2의 9개 반사실 정책이다. `node --expose-internals games/dd/native-time-policy-probe.cjs --check`로 대조한다.

## 배포 시간 갱신 원형 150ms / 500ms

배포 `script.js`의 생산율 갱신 150ms, Gold 적립 500ms 코드를 검증하는 [9개 정책 시계 실험](../../reports/dd-update-cadence-equivalence-20261210.md) · [고정 관측값](large-tick-policy-samples.json). 기존 500ms 즉시 생산 모델과 지정 정책에서는 일치했다. `node --expose-internals games/dd/large-tick-policy-probe.cjs --check`로 재검증한다.

## Fire 강화 6종 원본 구매 동치성

[원본 Fire 구매 함수 96개 초기 상태](../../reports/dd-fire-native-purchase-20261210.md) · [고정 JSON](fire-native-buy-samples.json) · `node --expose-internals games/dd/fire-native-buy-probe.cjs --check`. Fire 500에서 강화4 단독 구매는 가능하지만 bulk는 구매하지 않는 경계 상태를 발견했다. 실제 Fire 조달/Dragon 진척과는 별도다.

## Dragon 단계 구매/보유 문턱 비교

[Dragon 업그레이드 1~10과 첫 Dragon·Fire 탭 해금 37개 원본 실행](../../reports/dd-dragon-threshold-audit-20261210.md) · [고정 JSON](dragon-threshold-samples.json). 업그레이드 5~10은 Gold가 충분하면 단계가 바뀌지만 **Gold가 감소하지 않는다**. 함수에는 이전 Stage 확인이 없으며 UI 정상 경로는 후속 검증 대상이다.

## Gold·Fire·Dragon 초기 30분 정책 분석

[8정책×1800초·480관측](../../reports/dd-gold-fire-dragon-1800s-20261211.md) · [정밀 JSON](gold-fire-dragon-policy-samples.json) · `node --expose-internals games/dd/gold-fire-dragon-policy-probe.cjs --check`. 정상 UI 반복 호출이 아닌 명시한 스케줄에서 원본 구매/해금/초기 생산 함수를 조합했다. 30분에 Gold250만 미달로 Dragon 성체 구간은 미검증.

## Adult Dragon까지 저축하는 4시간 원본 함수 궤적

[광부 구매 중단 후 Gold 250만 도달 정책 4개](../../reports/dd-adult-dragon-savings-14400s-20261211.md) · [480개 체크포인트](adult-dragon-savings-samples.json) · `node --expose-internals games/dd/adult-dragon-savings-probe.cjs --check`. 구매 정책/Fire1 정책별 Stage2 해금 시간 7,112~7,659.5초와 Fire/s ×100를 검증했다. 전체 게임 엔진 진행은 아님.

## 성체 Dragon 이후 Fire2·4·5 실제 구매 함수와 4시간 성장 (2026-12-11)

[14개 고정 원본 투자 정책 분석](../../reports/dd-post-adult-fire-investment-14400s-20261211.md) · [전체 1,680 체크포인트](post-adult-fire-investment-samples.json) · [재현 코드](post-adult-fire-investment-probe.cjs). 원본 Gold/Fire 생산 분기와 Fire2/4/5 구매를 실제 실행했으며, 기존 4시간 **부분 모델 종료 상태를 주입**해 추가 4시간 관측했다. Fire1 구매+2/4/5 투자 정책은 Gold2천만 35.5초, Gold10억 717.5초(모두 주입 이후 경과시간). Stage3 요구 Gold1조는 14정책 모두 미도달. Alchemy/Platinum/전체 생산·원본 UI·정상 저장 경로 미실행, M2 유지.

## 성체 Dragon 이후 16시간 Fire 투자·Stage3 접근 (2026-12-11)

[공식 고정 원본 함수 16시간·4정책/128개 체크포인트](../../reports/dd-stage3-16h-native-20261211.md) · [원본 관측 고정 JSON](stage3-long-horizon-samples.json) · `node --expose-internals games/dd/stage3-long-horizon-probe.cjs --check`. 기존 4시간 원본 32개 겹침 체크포인트와 구매 이벤트 동일성 검증. Fire1 보유+Fire2/4/5 정책 Gold 3833.7억/16시간, Stage3 Gold1조 미도달. 주입 이전 상태와 전체 UI/Alchemy 제외, M2 및 자동 밸런스 불가 유지.

## 원본 Stage3 실제 구매 48시간 정책 (2026-12-11)

[Stage2 이후 48시간 고정 원본 구매·생산 전이](../../reports/dd-stage3-48h-native-20261211.md) · [관측 JSON](stage3-48h-native-samples.json) · `node --expose-internals games/dd/stage3-48h-native-probe.cjs --check`. 기존 Stage2 16시간 결과 32개 체크포인트·이벤트 재현, Fire1 보유+2/4/5 정책에서 **119,709초에 Stage3 진입**, Gold 1조 차감 후 Gold 약102,912; 48시간 종료 Stage3과 Gold 약1.2724조 확인. 이전 4시간 축소 종료 상태 주입·Alchemy/전체 원본 루프 제외로 M2 유지.




## Stage3 구매/보류 원본 후속 1시간 대조 (2026-12-11)

[이전 Stage3 48시간 원본 경로의 118800초 상태에서 재생한 두 정책](../../reports/dd-stage3-suffix-counterfactual-20261211.md) · [고정 JSON](stage3-suffix-counterfactual-samples.json) · `node --expose-internals games/dd/stage3-suffix-counterfactual-probe.cjs --check`. 구매 정책은 첫 Stage3 119709초·Gold1조 차감을 재현하고 이전 48시간 원본 관측 두 점과 모든 필드 일치. 122400초 Fire/s는 구매 206,579,326 대 보류 2,039,794, Gold는 구매 약351억 대 보류 약1조292억. 부분 모델에서 복원한 상태이며 M2/전체 UI 미검증.

동일 상태에서 `dragonStage=2/3`만 다르게 하는 [원본 생산식 격리 실험](stage3-isolated-rate-samples.json)에서는 Fire/s가 **정확히 100배**, Gold/s는 **동일**했다. 실제 후속 3600초 정책의 Fire/s 약101.275배는 Fire 강화 재투자 효과가 더해진 결과다. 격리 호출 E2/M1은 정상 플레이 증거가 아니다.
