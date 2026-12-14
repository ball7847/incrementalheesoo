# Shark 원본 세 번째 Prestige 정책 비교 분석 계약

두 정책의 새 원본 Chromium 실행으로 생성된 `shark-third-prestige-buy-p1-result.json` 및 `shark-third-prestige-save-shard-result.json`을 비교하는 **파생 분석**이다. 원본 공식 소스 PIN `7c4003568bc62e070cb35e612674efce9ee2ef90`, 56개 SHA-256, 각 독립 새 시작, 10Hz 스크립트 입력·원본 30fps 경제 루프를 전제로 한다.

```sh
python growth-models/shark_third_native_policy_analysis.py \
  --buy-p1 shark-third-prestige-buy-p1-result.json \
  --save-shard shark-third-prestige-save-shard-result.json \
  --output shark-third-native-policy-comparison.json --check
```

각 정책에서 첫·둘째 UI Prestige 시간이 기존 [동결 원본](../games/shark/second-prestige-7200s-summary.json)과 동일한지 검증한다. 이후 세 번째 Prestige는 **가능 시각과 실제 리셋 버튼 클릭 시각을 구분**하고, 출처에서 검증한 0.1게임초 입력 틱 차이를 보존한다. 셋째 환생에서 Shard 보상 지급, Prestige 횟수 3, 원본 상태 초기화가 확인된 경우에만 실제 소요 시간을 기록한다.

세 번째 환생이 7,200게임초 내 발생하지 않으면 `right_censored=true`·소요 시간 `null`이다. 하나라도 미관측이면 투자 정책 간 소요 시간 절감량/절감률은 **계산 불가(null)**다.

둘 다 관측된 경우에만 다음 수식을 사용한다.

```text
각 3회차 환생 간격 = 세 번째 실제 UI Prestige 시각 - 두 번째 실제 UI Prestige 시각
p1 투자 단축(게임초) = Shard 저축 간격 - 첫 p1 투자 간격
p1 투자 단축(%) = 단축(게임초) / Shard 저축 간격 × 100
```

첫 Shard 투자 정책은 첫 Prestige 직후 p1을 산 뒤 **두 번째 환생에서 새로 얻은 Shard는 저축**한다. 첫 Shard 저축 정책은 첫 번째와 두 번째 모두 저축한다. 이 차이를 임의로 동일 정책이라 표기하거나 다른 강화 구매 최적성으로 일반화하면 안 된다.

기존 제한된 E4/M3 2개 인증은 변동 없고, 이번 3회차 원본 실험은 M2 경로 관측이며 전체 게임/실제 사람 플레이/자동 밸런싱을 검증하지 않는다.

**실제 세 번째 Prestige 데이터 확보와 엄격 CI 완료 후에만 숫자·결론을 보고서에 추가한다.** 이 문서와 합성 회귀 테스트 자체는 세 번째 환생 발생을 입증하지 않는다.
