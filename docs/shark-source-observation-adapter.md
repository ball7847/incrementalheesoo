# Shark 공식 원본 두 번째 Prestige 동결 관측의 설계 비교 입력

이 어댑터는 게임 공식 소스 버전 `7c4003568bc62e070cb35e612674efce9ee2ef90`의 **기존 M2 동결 결과**를 시간 관측 포맷으로 변환한다. Chromium을 새로 실행하거나 E4/M3 인증을 추가하지 않는다.

[동결된 공식 원본 측정 JSON](../games/shark/second-prestige-7200s-summary.json)에는 56개 공식 소스 파일의 SHA 검증과 30fps 경제 루프·10Hz 스크립트 입력, 첫 프레스티지부터 두 번째까지 동일한 두 정책의 도달 시각이 들어 있다.

| 정책 | 첫 Prestige 실제 UI | p1 구매 UI | 두 번째 가능 | 두 번째 실제 UI |
|---|---:|---:|---:|---:|
| `buy-p1` | 6,387.1 | 6,387.2 | 첫 리셋 후 2,105.7 | 8,492.9 |
| `save-shard` | 6,387.1 | 실행하지 않음 | 첫 리셋 후 6,387.1 | 12,774.3 |

두 번째 리셋까지의 **실제 환생 간격**은 `buy-p1`에서 2,105.8게임초, `save-shard`에서 6,387.2게임초다. `secondReadySinceFirstReset`은 리셋 **가능** 시각이므로, 실제 UI 리셋보다 0.1게임초 빠른 점을 그대로 유지한다.

## 명령

```sh
python growth-models/shark_to_balance_observations.py --policy buy-p1 --output /tmp/shark-p1-observations.json
python growth-models/shark_to_balance_observations.py --policy save-shard --output /tmp/shark-save-observations.json
python -m unittest discover -s tests -p 'test_shark_balance_observations.py' -v
```

각 파일은 `prestige:shark#1`, `prestige:shark#2`, `cycle:shark#1`을 **실제 UI 리셋 시각**으로 기록한다. `purchase:p1#1`은 즉시 투자 정책에서 관측값, 저축 정책에서는 두 번째 UI 리셋까지 **우측 검열**로 기록한다. 저축 정책이 무한히 p1을 구매하지 않는다는 예측을 하지 않는다.

관측치들은 `source.kind=external_original_runtime`, 정책/초기상태/게임초 계약, 원본 JSON의 실제 파일 SHA-256과 핀 버전을 포함한다.

## 충족되지 않은 정합성 조건

이 도구는 사용자가 작성할 `balance` 경제의 비용·성장 수치가 실제 Shark와 일치한다고 주장하지 않는다. 원본은 누적 Fish, 19단계 Shark 레벨, 구매 순서 s1/s2/s3, Shard 소비 p1, 30fps 생산 엔진과 10Hz 입력·리셋 버튼 처리를 사용한다. 기존 단순 생산/가격 JSON으로 충분하다고 **검증되지 않았으며**, 이 결과를 이용해 자동 밸런싱하거나 3회차 환생 시간을 생성하지 않는다.

원본 7200초 정책은 **M2**이며, 저장소의 별도 **E4/M3 첫 s2 인증 구간과 합산하거나 이 구간을 M3로 승격해서는 안 된다**. 실제 신규 모델 비교는 원본과 같은 시작 상태·정책·틱·UI 이벤트 기준을 추가로 구현한 후에만 의미가 있다. `compare-observations`의 참조 바이트 검증은 이 별도 실행 대조의 대체 수단이 아니다.
