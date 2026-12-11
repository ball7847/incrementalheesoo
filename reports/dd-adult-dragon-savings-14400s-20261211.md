# DodecaDragons Gold 저축 정책과 Adult Dragon 최초 진입 (2026-12-11)

## 출처 및 재현

[원본 Gold·Fire·Dragon 30분 모델](dd-gold-fire-dragon-1800s-20261211.md)을 이어받되, **Fire 탭을 해금하는 순간 광부 구매를 중단하고 성체 Dragon Gold 250만을 모으는 정책**을 추가했다. 원본 배포 [gold.js](https://demonin.com/games/dodecaDragons/scripts/gold.js), [fire.js](https://demonin.com/games/dodecaDragons/scripts/fire.js), [dragon.js](https://demonin.com/games/dodecaDragons/scripts/dragon.js), [script.js](https://demonin.com/games/dodecaDragons/scripts/script.js) 등 6개 자산의 SHA-256을 고정하고, 구매·해금 함수는 실제 원본을 호출한다.

[4개 정책 전체 관측 자료](../games/dd/adult-dragon-savings-samples.json) · [재현 스크립트](../games/dd/adult-dragon-savings-probe.cjs). `node --expose-internals games/dd/adult-dragon-savings-probe.cjs --check`로 **4정책 × 14,400초(4시간)**, 2분 간격 **480개 체크포인트**를 검증한다.

## 시간 모델

초기 Gold0, Fire0, 광부0, Dragon Stage1, 클릭 Gold1; 150ms마다 초기 Gold/s·Fire/s 원본 식을 재평가하고 500ms마다 적립한다. 클릭 1회/초, Dragon 해금 Gold200과 Fire 탭 해금 Gold5000을 먼저 수행한다. Fire 탭 해금 후 광부를 더 사지 않고 Gold 250만을 모은다. Gold ≥ 250만에서 원본 `upgradeDragon(1)`을 실행해 성체 Dragon Stage2를 획득한다. Fire 강화1 구매 여부와 처음 광부 single/bulk 구매 여부를 각각 나눈다.

**이 시간·구매 스케줄은 실험 설정이지 브라우저 전체 실행이 아니다.** 다른 강화·업적·Fire 배율, 자동화, 오프라인, 실제 UI 조건은 포함되지 않는다.

## 원본 실행 결과

| 광부 초기 정책 | Fire 강화1 | Dragon 해금 | Fire 탭 해금 | **성체 Dragon 진입** | 4시간 후 광부 | 4시간 후 Fire 강화1 |
|---|---|---:|---:|---:|---:|---:|
| single | 미구매 | 164초 | 501초 | **7,652초** | 58 | 0 |
| single | 구매 | 164초 | 501초 | **7,112초** | 58 | 23 |
| bulk | 미구매 | 173초 | 508초 | **7,659.5초** | 58 | 0 |
| bulk | 구매 | 173초 | 508초 | **7,119.5초** | 58 | 23 |

- 같은 광부 구매 정책에서 Fire 강화1을 구매한 실험은 성체 Dragon 진입이 **540초(9분)** 빨랐다. 계산: `7652 - 7112 = 540`, bulk `7659.5 - 7119.5 = 540`.
- Fire 강화1을 구매하지 않았을 때에도 원본 Stage2의 Fire/s ×100이 적용돼 최종 Fire/s=100이었다. 강화1 Lv23에서는 Stage2 배율과 조합해 최종 Fire/s≈9,448.46이었다.
- 4시간 종료 시 강화1 미구매 single Gold≈3,859,213, 구매 single Gold≈5,044,289였다. 이번 *저축 정책*에서는 Gold 잔액까지 구매 쪽이 높아졌으나 이것이 모든 구매 정책의 우위를 의미하지 않는다.

## 중요한 관찰 및 한계

이전 30분 동안 광부를 계속 구매하는 8개 경로는 성체 Dragon 요구 Gold 250만에 도달하지 못했다. 반면 광부 구매를 특정 시점부터 중단해 저축한 4개 실험에서는 원본 함수를 호출하여 **Stage2 진입과 그 이후 Fire 생산 변화까지** 관측했다. 이는 **강화 최적화 문제를 해금 우선순위/저축 시점과 분리할 수 없다는 증거**다.

본 결과는 사용자 설정을 모델에 주입하고 일부 원본 생산식과 구매·해금 함수를 호출한 제한 재현이다. 실제 게임 전체 생산·업적·UI 진행, 선행 조건, 최적 행동, 정상 유저 플레이의 완료 시간이나 실측 평균을 주장하지 않는다. 또한 Dragon Stage3 이상까지 실행한 자료는 아니다.

전체 정규화 레코드 2,551건·대표 수식 47개는 변경하지 않았다.
