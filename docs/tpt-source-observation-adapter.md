# TPT 공식 원본 두 번째 Prestige 시간 → 설계 모델 관측 데이터 어댑터

이 도구는 **이미 커밋되어 검증된 원본 브라우저 실행 자료**를 모델 대조용 이벤트 관측 JSON으로 바꾼다. 게임을 새로 실행하거나 설계 모델의 정합성을 인증하지 않는다.

- 원본 게임: Prestige Tree Rewritten (TPT) 1.3.1.
- 공식 GitHub 고정 소스 커밋: `cec9198c8ce9a5c6d107179871cbe84fab92ae0d`.
- 원본 UI 자료: [source frozen](../games/tpt/tpt-native-ui-two-prestige-summary.json)와 [M3 한정 증거](../growth-models/tpt-scoped-two-prestige-m3-evidence.json).
- 이미 원본 UI/참조 체크포인트가 검증된 **한정 경로**이며, 최신 공개 배포의 `index.html` SHA 불일치와 50ms 원본 게임 루프 한계는 유지한다. 사람의 실제 경과시간은 아니다.

## 원본 동결 결과

| 정책 | 첫 P 리셋 | p11 실제 UI 구매 | 두 번째 P 실제 UI 리셋 |
|---|---:|---:|---:|
| `buy-now` | 0게임초 | 0게임초 | 10.05게임초 |
| `buy-at2` | 0게임초 | 2게임초 | 12.05게임초 |
| `no-p11` | 0게임초 | 25초까지 미관측 | 25초까지 미관측 |

첫 P는 사용자 Points10에서 실제 초기 UI 클릭을 완료한 시각이다. 다른 두 경로의 구입/리셋 시간은 원본 동결 자료에서 직접 읽는다. `no-p11`의 두 번째 환생 도달 시간은 **null 미관측**이고 25초는 관측 종료 시각이므로 **25초에 리셋했다는 뜻이 아니다**.

## 명령

```sh
python growth-models/tpt_to_balance_observations.py --policy buy-now --output /tmp/tpt-buy-now-observations.json
python growth-models/tpt_to_balance_observations.py --policy buy-at2 --output /tmp/tpt-buy-at2-observations.json
python growth-models/tpt_to_balance_observations.py --policy no-p11 --output /tmp/tpt-no-p11-observations.json
python -m unittest discover -s tests -p 'test_tpt_balance_observations.py' -v
```

출력되는 이벤트 레이블은 `prestige:p#1`, `purchase:p11#1`, `prestige:p#2`, `cycle:p#1`이다. `cycle:p#1`은 첫 P와 두 번째 P 사이 간격이고, 이 원본 구간에선 첫 P가 0초이므로 두 번째 P 누적 시각과 **숫자는 우연히 같지만 의미는 다르다**.

`source.declared_sha256`은 동결 JSON **실제 파일 바이트**의 SHA-256으로 생성한다. 이 해시를 사용해 나중에 모델 관측 대조 도구의 `--verify-evidence-root`로 동일 원본 데이터 파일의 무결성을 검사할 수 있다.

## 진짜 모델 비교의 선행 작업

이 어댑터는 대응하는 `balance` 경제 JSON을 생성하지 않는다. 실제 비교하려면 모델에 원본 소스에 부합하는 **첫 P 초기 Points10, P 환생 보상, p11 구매/효과, 50ms 게임 틱, 실제 Vue UI 동작/원본 캐시 한 틱 지연, 원본 정책별 입력 시점**을 설계 엔진으로 별도 구현·검증해야 한다.

- `comparison_contract.initial_state_id`는 출력된 `scenario.initial_state_id`와 같아야 한다.
- `comparison_contract.policy_id`는 해당 정책별 `tpt-original-ui-buy-now` 등과 같아야 한다. 기본 정책만 동일한 모델에 세 원본 정책을 섞으면 안 된다.
- 두 파일의 `time_unit`은 `game_seconds`여야 한다. 원본 50ms 시뮬레이터의 게임초이므로 실제 인간 플레이 시간으로 해석하지 않는다.
- `python -m balance compare-observations MY-TPT-MODEL.json /tmp/tpt-buy-now-observations.json --verify-evidence-root .`은 모델 준비 후에만 의미 있는 비교다. 이때도 관측 계약은 **선언값**, 원본 모델 동등성은 별도 검증 항목이다.

**이 단계 자체의 성과:** 고정 실제 원본 게임 기록을 새로운 설계 도구의 입력 스키마에 오차 없이 연결하는 데이터 어댑터. 외부 런타임 재실행 추가0, 신규 E4/M3 인증0, 자동 밸런스 적격 증가0.
