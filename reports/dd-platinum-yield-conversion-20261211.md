# DodecaDragons Platinum 전환 지급 수식 — Gold×Fire6 20상태 원본 실험

## 범위

공식 고정 `scripts/script.js`의 `updateSmall`에서 Platinum 지급량을 계산하는 실제 구문부터 `.floor()`까지 원본 그대로 추출해 평가한 뒤 `scripts/alchemy.js`의 `platinumConvert()`를 그대로 실행했다. 원본 `scripts/break_eternity.js` Decimal과 `scripts/constants.js`를 사용했으며 관련 4파일의 SHA-256을 검증했다.

[원본 실험 코드](../games/dd/platinum-yield-conversion-probe.cjs) · [20개 결과 JSON](../games/dd/platinum-yield-conversion-samples.json) · [최초 CI 실행](https://github.com/ball7847/incrementalheesoo/actions/runs/48793917327).

**주입 조건**: 해금 단계3, Gold 1천/100만/2천만/10억/1조 중 1개, Fire 강화6의 구매 수0/1/2/3. 후반 Uranium·Sigil·Holy Tetrahedron·Challenge/Hell 보정은 비활성. 실험 전에 Gold와 Fire6을 주입했으므로 정상 플레이 도달시간은 아님. UI·updateSmall 전체·Gold 자동생산·해금 시간·쿨다운 경과는 미검증(M1).

## 원본 지급량(변환 후 Gold=0, 쿨다운=3)

| 보유 Gold | Fire6 0 | Fire6 1 | Fire6 2 | Fire6 3 |
|---:|---:|---:|---:|---:|
| 1,000 | 9 | 29 | 52 | 83 |
| 1,000,000 | 19 | 59 | 105 | 166 |
| 20,000,000 | 24 | 72 | 128 | 202 |
| 1,000,000,000 | 29 | 89 | 158 | 250 |
| 1,000,000,000,000 | 39 | 119 | 210 | 333 |

이는 원본의 `floor(log2(Gold + 1) × 3^(Fire6^0.6))`가 후반 추가 효과 없는 조건에서 실제 Decimal 연산을 거친 결과다. 실제 `platinumConvert()`를 통해 표의 Platinum을 지급하고 Gold는 0, 쿨다운은 3으로 변경되는 것을 확인했다.

**동일 Gold 2천만의 Fire6 레벨0→3 지급량**: Platinum 24→202, 지급량 비율 202/24=**8.416666...배**. 동일 Gold 2천만, Fire6 3개일 때 최초 Platinum 강화1의 200개 가격을 충족하는 것은 주입 조건 실험에서 확인 가능하지만, 실제 Gold 보유와 Fire6 3개 동시 도달 가능성이나 전환 전략의 우월성까지 증명하는 자료는 아니다.

## 게임 설계 적용 시 검토할 부분

한 번의 큰 재화 전환에서는 **희생한 재화의 가치(현재 Gold 전체 차감)**, **강화에 의한 지급 배율**, **받은 Platinum의 최소 구매 조건**, **3초 쿨다운**을 따로 기록해야 한다. Gold가 수천 배 늘어도 로그 변환 구간에서는 받는 Platinum 증가가 작을 수 있으며, Fire6 투자의 생산 배율이 재화 전환의 구매 가능성 자체를 바꿀 수 있다.

실제 시간축/성장 효율 평가를 하려면 Gold 생산·Fire6 구매 가격·Alchemy 해금 차감·변환 타이밍과 재구매를 원본 전체 스케줄러로 연결해야 한다. 이 실험은 **E2 원본 수식 분기 + 원본 변환 호출의 제한적 증거, M1**, 자동 밸런싱 준비·M3 인증으로 올리지 않는다.
