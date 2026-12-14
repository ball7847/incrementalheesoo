# E4/M3 검증 성장 구간 전용 인덱스 — Shark·TPT

## 목적

기존 6게임·14개 제한적 성장 구간 레지스트리에는 주입 상태와 부분 원본 VM이 포함되어 있어, 신규 게임 밸런싱의 확실한 정상 플레이 근거로 자동 승격하면 안 된다. 별도 `verified-m3-segments.json`은 실제 원본 Chromium의 정상 시작 상태·UI 또는 원본 함수 참조를 교차검증해 **E4/M3로 범위 제한 인증한 정확히 두 구간만** 반환한다.

[동결 인덱스](../growth-models/verified-m3-segments.json) · [원본 증거에서 자동 재계산](../growth-models/verified_m3_catalog.py) · [테스트](../tests/test_verified_m3_segment_catalog.py) · [재실행 CI](../.github/workflows/verified-m3-catalog.yml).

## 현재 인증 데이터

| 게임 | 인증한 원본 성장 구간 | 정책·도달 시각 | 참조 체크포인트 | 증거 범위 |
|---|---|---|---:|---|
| Shark | 공식 새 게임→첫 s2 구매 | s1 중단120초 정책 188.2 게임초, s1 미구매 320초 내 미도달 | 33개 | 배포 원본 56/56 SHA 일치, 10Hz와 30Hz 비교 |
| Prestige Tree Rewritten | 공식 고정 GitHub 원본 새 게임→첫 P→p11→두 번째 P | p11 즉시10.05초, 2초 늦게12.05초, 미구매25초 내 미도달 | 47개 | 고정 GitHub 소스14개, 공개 배포와는 13/14 SHA 일치, index.html 차이 |

두 게임의 재화 원시 수치를 같은 단위로 합산하거나 원본 이벤트 시각을 실제 사람의 플레이 시간으로 간주하지 않는다. 원본 입력 정책, 가상 게임 초 및 관측 창에 한정된 값이다.

## 사용 및 검증

```bash
python growth-models/verified_m3_catalog.py --check
python growth-models/verified_m3_catalog.py --check --game shark
python growth-models/verified_m3_catalog.py --check --game tpt
python -m unittest tests/test_verified_m3_segment_catalog.py -v
```

`--check`는 2개 인증 JSON을 다시 읽고 원본 파일수·시간·결측 기준선·참조 오차·배포 차이·자동 밸런스 금지 플래그를 확인하며 생성된 인덱스와 동등성을 검사한다. 정책 결과를 새로 시뮬레이션하는 검사는 각 게임의 별도 Chromium CI가 맡는다. **동결 인덱스 일치만으로 외부 원본 재현이 검증됐다고 주장해서는 안 된다.**

## 설계 활용 범위

수치·이벤트 정의·원본 출처가 검증된 구간만 조회할 수 있어 신규 게임의 `첫 s2 유사 기술 해금` 및 `첫·두 번째 환생`과 같은 목표 이벤트별 테스트 계획을 만드는 근거가 된다. 하지만 Shark Fish와 TPT Points의 물리적 재화 단위·목적이 다르므로 절대 생산량을 비교하지 않는다.

기존의 다른 원본 4게임 M1/M2 근거, 첫 Prestige 이후 p1 투자 실험, Shark 두 번째 Prestige 검증 후보는 이 인덱스의 두 인증 구간을 늘리지 않는다. **엄격 자동 밸런싱 적격은 0개이며**, 사용자 신규 게임에 원본 계수나 가격을 임의 입력하지 않는다.
