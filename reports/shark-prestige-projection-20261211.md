# Shark pre-Prestige 제한 모델: 투자 상한·재투자·행동 빈도 (2026-12-11)

> 후속 검증에서 s3 캐시 지연을 수정했다. 아래 표는 수정 전 예측 이력이며 최신 값은 JSON과 [원본 실행·회복 보고서](shark-prestige-native-recovery-20261211.md)를 따른다. 원본 네 정책과 실제 리셋/회복 관측을 확보했지만 M3/독립 브라우저 검증은 아니다.

## 출처 및 증거 범위

고정 공식 소스 SHA [7c4003568bc62e070cb35e612674efce9ee2ef90](https://github.com/MrRedShark77/shark-incremental/tree/7c4003568bc62e070cb35e612674efce9ee2ef90).
[레벨·강화](https://github.com/MrRedShark77/shark-incremental/blob/7c4003568bc62e070cb35e612674efce9ee2ef90/js/features/shark.js) · [재화](https://github.com/MrRedShark77/shark-incremental/blob/7c4003568bc62e070cb35e612674efce9ee2ef90/js/modules/currency.js) · [스케일링](https://github.com/MrRedShark77/shark-incremental/blob/7c4003568bc62e070cb35e612674efce9ee2ef90/js/modules/scalings.js) · [리셋](https://github.com/MrRedShark77/shark-incremental/blob/7c4003568bc62e070cb35e612674efce9ee2ef90/js/features/resets.js).

이 실험은 **축소 산술 모델(M2, E2 범위의 기존 원본 체크포인트 근거)**이다. 320초 이후 원본 직접 실행이 완료되었다고 주장하지 않는다. 원본 10Hz s1-stop120-s2once의 320초 관측 상태(Lv9/s1=61/s2=1, Fish 약 9.93166e8)를 공동 출발점으로 한다. 완전한 저장 상태가 아니라 관측 필드만 사용한다. 자동 밸런스 승인·M3·독립 브라우저 실행은 모두 false.

기본 조건의 레벨 비용 10^L (L≤10), 10^(L²/10) (10<L<100), Fish/s = L×(2+s2)^L×(s1+1)^(1+s3/2), s1 비용 100×1.1^s1, s2 비용 10^(6+s2^1.25), s3 비용 10^(21+3×s3^1.25) (s3<30). 후기 연구, 비중립 배율, 기타 기능과 저장/오프라인은 제외한다. 생산 후 레벨→s1→s2→s3 순서로 각 1회씩 조건부 구매한다. 누적 Fish 1e36을 처음 넘으면 중단하며 실제 Prestige 리셋은 축소 모델에서 실행하지 않는다.

## 실행된 축소 모델 회귀

- 10Hz 원본: 120→320초, 3정책 ×20개 =60 체크포인트.
- 30Hz 원본: 42→120초, 4정책 ×8개 =32 체크포인트(반복/리셋 시도 정책의 해당 구간은 동일 경로).
- 92개 대조점의 레벨·s1·s2 상태 불일치 0. 최대 Fish 상대차 2.858029482914703e-13. 오차 정의 abs(model-source)/max(1,abs(source)). 이 결과는 제공된 **초기 관측 구간에만** 해당한다.
- 29개 상한/재투자 정책 ×3개 생산/행동 시계=87행. 비교용 6정책 ×3시계=18행은 별도 집계이며 일부 정책은 중복한다. 기존 통합 원본 성장 구간 수·원본 정책 수에는 합산하지 않는다.

## 10Hz 생산/10Hz 의사결정 예측

시간은 원래 게임 시작 기준의 모델 누적 초; 320을 빼면 이번 연장 구간 시간이다. 미도달은 7200초까지 관측되지 않았음을 뜻한다.

| 정책 | Lv15 | 첫 s3 | Prestige 조건 | 320초 이후 구매 횟수 |
|---|---:|---:|---:|---:|
| s2 1회 유지 | null | null | null | 2 |
| s2 위주 | 838.6 | 1096.1 | null | 21 |
| s1 상한150 | 535.7 | 641.4 | null | 114 |
| s1 상한300 | 436.5 | 489.6 | null | 268 |
| 상한300 후 첫 s3 이후 무제한 | 436.5 | 489.6 | 5121.9 | 764 |
| s1 상한400 | 480.1 | 519.9 | 3839.0 | 368 |
| s1 상한600 | 979.9 | 1387.7 | 3052.2 | 568 |
| 모두 반복 구매 | 979.9 | 1387.7 | 6046.1 | 764 |

29개 후보 중 20개가 Prestige 조건에 도달했다. 목표별 최소 시간은 Lv15와 첫 s3는 상한300, Prestige 조건은 상한600. 상한600과 무제한의 절대 게임시간 차는 2993.9초, 상대 49.515...% 단축(2993.9/6046.1). 공동 출발 이후 경과시간 기준은 2993.9/(6046.1-320)=52.28...%. 사용자의 전체 최적 전략이나 실제 인간 입력으로 해석하지 않는다. 

## 생산 시계와 구매 빈도 분리

10Hz/10Hz 및 30Hz/10Hz에서 상한300 Lv15/첫 s3=436.5/489.6, 상한600 Prestige 조건=3052.2. 반면 30Hz/30Hz에서는 각각 430.333.../483.366... 및 3119.8초. 결정 빈도 증가가 모든 목표를 빠르게 만들지 않는 반례다. 생산 틱만 세분한 결과와 구매 행동 예산을 동시에 늘린 결과를 분리한다. 30Hz 시나리오도 10Hz에서 관측한 320초 상태를 공동 출발점으로 사용했으므로 30FPS 전체 신규 게임 진행 실측값은 아니다.

## 재현 및 다음 작업

```sh
node games/shark/prestige-projection.cjs --check
python tools/fetch_evidence.py shark --directory ../work
node games/shark/prestige-native-sparse-probe.cjs
node games/shark/prestige-native-sparse-probe.cjs --all
```

[고정 모델 결과](../games/shark/prestige-projection-samples.json) · [원본 검증용 스크립트](../games/shark/prestige-native-sparse-probe.cjs) · [전용 CI](../.github/workflows/shark-prestige-projection.yml).

원본 희소 이벤트 실험은 신선한 초기 상태에서 원본 updateTemp/calc/구매/Prestige reset 및 p1 구매를 호출하도록 작성했다. 비용/생산으로 예상한 경계 앞에서 멈추고 원본 Decimal 함수가 구매를 판단한다. 시간 간격을 합쳐 실행하므로 독립 브라우저 실험이 아니다. 원본 캐시 확보 및 CI 성공 전까지 이를 신규 원본 관측으로 등록하지 않는다. 기존 320초 원본 상태·도달 시간 및 축소 모델의 목표 시각과 대조하는 검증 조건이 포함된다. 현재 직접 Git clone의 DNS 제한 및 일괄 원본 파일 호출 수 제한 때문에 전체 원본 VM의 로컬 실행은 미완료다.

후속: CI 로그에서 실제 도달·리셋·p1 효과를 확인하고 원본 결과를 별도 고정, 실패 시 차이를 먼저 해결한다. 첫 Prestige 이후 회복·두 번째 Prestige, 정상 브라우저 참조 대조, 다른 게임과 비교 가능한 지표는 별도 작업이다.
