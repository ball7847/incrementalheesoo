# Shark Incremental 비용 함수 117개 · 351표본 확장 감사

2026-12-10 고정 배포 버전 `7c4003568bc62e070cb35e612674efce9ee2ef90`에서 원본 웹게임 JS를 SHA-256 검증 후 실행했다.

## 범위

| 원본 레지스트리 | 비용 함수 | 레벨 0·1·2 표본 |
|---|---:|---:|
| SHARK_UPGRADES | 23 | 69 |
| AUTOMATION | 23 | 69 |
| REMNANT_UPGS | 20 | 60 |
| SPACEBASE_UPGS | 22 | 66 |
| UNDEAD.upgrades | 8 | 24 |
| DECAY_CHAIN | 17 | 51 |
| RUNE_UPGS | 4 | 12 |
| **전체** | **117** | **351** |

기존 23개 SHARK_UPGRADES의 비용 함수를 제외한 신규 함수 94개에 대해 282회 호출했고, **호출 오류 0건**이었다. 호출 매개변수는 각 비용 함수에 `E(0)`, `E(1)`, `E(2)`를 전달한 것이다. 모든 값은 **기본 세이브 상태에서 네 번의 임시 상태 갱신 이후의 함수 출력**이며 실제 구매 동작·할인·통화 지불·해금 여부의 검증은 아니다.

예: `AUTOMATION.shark`는 샘플 비용이 1,000 / 3,000 / 9,000, `AUTOMATION.su`는 1,000 / 2,000 / 4,000을 반환했다. 원본 함수에 조건별 보정이 존재할 수 있으므로 이를 모든 게임 단계에 적용되는 확정 가격 공식으로 단정하지 않는다.

`REMNANT_UPGS`, `RUNE_UPGS` 등에는 `ee100`처럼 다층 지수 표현이 있다. 일반 Python float로 변환·연산해서는 안 된다. 재검증은 지수와 레코드 ID/원본 근거의 일치를 필수로 하고, 제한된 엔진 가수 표현 변동만 허용한다.

## 저장과 재현

- 기존 23개: `games/shark/upgrade-cost-samples.json`
- 신규 94개: `games/shark/extended-cost-samples.json`
- 통합 117개 정규화 레코드: `games/shark/cost-records.json`
- 원본 실행 비교: `games/shark/upgrade-cost-probe.cjs --check`, `games/shark/extended-cost-probe.cjs --check`
- 정규화 재생성: `python games/shark/normalize_costs.py`
- Python 스냅샷 검사: `python -m unittest discover -s tests -p test_shark_cost_samples.py -v`

```sh
python tools/fetch_evidence.py shark --directory ../work
node games/shark/upgrade-cost-probe.cjs --check
node games/shark/extended-cost-probe.cjs --check
python database/query.py records --game shark --kind upgrade
python database/query.py records --game shark --kind automation
```

전체 6게임 정규화 레코드 **2,547개**(기존 2,453 + 신규 94개), 공식 레코드 수 **47개 유지**. 후보 전수 완료율은 여전히 미확정이며 351개 표본을 새로운 성장 시뮬레이터에 바로 연결하지 않는다. 다음 단계는 비용의 통화/구매/동적 할인, 실제 해금 상태·프레스티지 유지 및 구매별 다음 레벨 가격을 검증하는 것이다.
