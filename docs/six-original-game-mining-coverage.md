# 실제 6개 증분형 게임 마이닝 인벤토리 — 출처/의존성/범용성 감사

## 배경

게임 6개의 원본을 제공받았으므로, 가상의 강화 수십 개로 범용성을 주장하면 안 된다. 원본 마이닝 기록의 **실제 개수·타입·참조 관계·원본 근거·실행 모델 수용 여부**를 종합하여 다음 모델링 우선순위를 정해야 한다.

```sh
python -m balance.six_native_coverage --output /tmp/six-native-mining-coverage.json
python -m unittest discover -s tests -p 'test_six_native_coverage.py' -v
```

## 저장소 실제 원본 데이터

| 게임 | 원본 기록 수 | 검증된 기록 | 내부 참조 링크 |
|---|---:|---:|---:|
| Calculator Evolution `ce` | 187 | 187 | 146 |
| The Prestige Tree `tpt` | 12 | 12 | 6 |
| DodecaDragons `dd` | 13 | 13 | 9 |
| Shark Incremental `shark` | 7 | 7 | 0 |
| Incremental Mass Rewritten `imr` | 7 | 7 | 0 |
| Antimatter Dimensions `ad` | 21 | 21 | 9 |
| **합계** | **247** | **247** | **170** |

**반드시 구분**: 247은 마이닝된 근거 있는 원본 **레코드 수**이다. 범용 엔진이 실행 가능한 생산기나 강화 247개가 아니며 6게임 전체 재현 성공을 의미하지 않는다. 170은 기록 사이의 `links` 엣지 수다. 링크가 0인 원본 게임에도 다양한 실제 메커니즘이 있을 수 있으며, 아직 관계가 기록되지 않았다는 뜻이다.

각 레코드는 `game_id`, 원본 ID, version, kind, VERIFY 상태, evidence의 `method/path/locator`를 검사한다. 링크가 미등록 ID를 참조하면 검사 실패. 보고서에 원본 레코드 SHA256과 근거 경로를 보존하며, 해당 명령에서 **외부 배포 원본 바이트를 새로 받아 SHA를 재검증하지는 않는다**.

## 범용 경제 엔진과의 검증 범위

- **TPT**: 첫 P→p11→두 번째 P 실제 UI 3정책 부분구간 원본 비교가 별도 기능에 존재한다. 특정 게임 전체·수백 업그레이드의 동등성은 입증되지 않았다.
- **CE**: 초기 CPU/Base 구매 5정책 부분 관측이 존재한다. 추가 공통 엔진 적용은 `balance/ce_original_bridge.py`에서 실제 Money 33ms 구간만 비교한다(별도 PR). 구매 판단과 프로그램·전체 게임을 그대로 재현하지 않는다.
- **DD, Shark, IMR, AD**: 소스 일부/실행 일부의 원본 검증은 각 게임의 기존 CI와 보고서에서 수행한다. **모든 강화·모든 환생·오프라인·UI 경로의 공통 엔진 동등성은 미확인**이다.

새 감사 명령은 링크가 170개 모두 해소된 사실만 말하며, 링크가 있다고 해서 자동으로 모델 계산식을 완성하지 않는다. 결과에 `full_original_game_parity_count=0`, `automatically_balance_eligible_game_count=0`, `external_original_source_bytes_verified_in_this_audit=false`와 레코드별 `not_certified_as_full_original_rule`을 출력한다.

## 다음 개발 항목 결정 기준

1. **실제 게임의 원본식, 상태전이, 재화·구매 순서, 프로그램 자동화 규칙**을 소스 위치와 연결한다.
2. 원본 6게임의 실행 가능한 경제 구조를 공통 모델에 명시적으로 매핑하고, 특수 효과 미지원이면 거부한다.
3. 같은 시작 상태·틱·정책에서 원본과 범용 모델의 이벤트 시각·재화 잔고·생산율을 직접 대조한다.
4. 부분 구간이 검증된 이후에만 가격·배율·해금 조건 변경의 가상 시뮬레이션을 수행한다.
5. 추천한 강화가 다른 강화의 효율을 망가뜨리는지 전구간 분석한 뒤, 원본 게임을 실제 수정·재검증하기 전까지 '가상 설계안'이라는 표시를 유지한다.

참조 기록 수가 큰 CE부터 모델 지원 범위를 넓히되, **원본 규칙 재현 없이 검증된 척 숫자만 만들어서는 안 된다**.
