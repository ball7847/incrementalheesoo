# 2026-12-10 원본 런타임 재현 및 신뢰성 감사

## 원본 소스 고정 및 자동 검증 확대

GitHub Actions PR/push에서 다음을 재검증한다.

| 게임 | CI 실행 | 검증 범위 | 제외 범위 |
|---|---|---|---|
| Calculator Evolution | `ce-runtime.yml` | 공식 배포 SHA, 기존 수식·효과 체크포인트와 연구 비용 48종 | 전체 게임 진행·후기 최적화 |
| Prestige Tree Rewritten | `four-game-runtime.yml` | 공식 배포 SHA, 인벤토리·11개 대표 동작 대조, 초기 시뮬레이션 | 28개 계층 전체 콜백과 모든 리셋 |
| DodecaDragons | `four-game-runtime.yml` | 공식 배포 SHA, 기존 8개 대표 동작과 광부 구매 정책 1,503개 초기 상태 | 전체 Gold/Fire/Alchemy/Sigil/후기 진행 |
| Shark Incremental | `four-game-runtime.yml` | 고정 원본 SHA, 691개 등록객체 구조와 7개 대표 공식의 런타임 표본 비교 | 느린 720틱×3정책의 전체 부분 궤적 재생 |
| Incremental Mass Rewritten | `four-game-runtime.yml` | 고정 원본 SHA, 1,469개 등록객체 구조와 7개 대표 공식, 955개 비용값 대조 | 느린 1,200틱×2정책 궤적, 동적 함수형 비용 58개 실행 |
| Antimatter Dimensions | `ad-pinned-runtime.yml` | 고정 원본 커밋, 766개 후보 인벤토리, 대표 공식 대조, 기존 초기 성장·민감도 결과 | 전체 Celestial/Reality 엔드게임 |

이 검증은 각 게임에서 이미 지정한 고정 버전과 대표 테스트 경로에 한정한다. 테스트 성공을 원본 게임 전체 메커니즘의 전수 검증으로 해석하면 안 된다.

## DodecaDragons 광부 구매의 전략별 불일치

원본 `scripts/gold.js`를 실행해 Gold 0~500 **정수 501개**마다 개별 구매 반복과 일괄 구매를 비교했다. Platinum 업그레이드의 인덱스 3을 0, 1, 2로 설정하여 총 **501 × 3 = 1,503개** 시작 상태를 조사했다.

| Platinum 업그레이드 인덱스 3 | 구매량이 다른 상태 수 | 첫 차이 Gold |
|---:|---:|---:|
| 0 | 35 / 501 | 66 |
| 1 | 53 / 501 | 41 |
| 2 | 57 / 501 | 41 |
| 합계 | **145 / 1,503** | — |

인덱스 0·Gold 66에서는 개별 구매로 광부 3개·잔액 0, 일괄 구매로 광부 2개·잔액 24가 되었다. 이는 출처 고정 런타임의 실험이며 해당 초기 상태·금액 범위 밖에서는 별도 검증이 필요하다.

결과는 `games/dd/miner-bulk-sweep-summary.json`에 저장했고 `games/dd/miner-bulk-sweep.cjs`로 회귀 테스트한다.

## IMR 재현의 수치 정밀도 위험

IMR을 SHA로 고정해 다시 실행했지만 `ELEMENTS.upgs`의 일부 초대형 비용에서 서로 다른 가수 값을 관측했다. 소스 변경이라는 증거는 없고, **차이가 발생하는 구체적인 원인은 확인하지 않았다**.

특히 `ELEMENTS.upgs` 79·81·108·255 네 엔트리는 단순 최하위 유효숫자 차이를 넘어선 재계산 차이를 보여 별도 예외로 식별했다. 다른 엔트리나 지수 변경에까지 예외를 확대하지 않는다.

- 숫자 엔진 출력은 가수/지수를 분리해 비교하며, 지수가 달라지면 실패한다.
- 작고 일반적인 가수 오차만 제한적으로 허용한다.
- 네 개의 특별 예외는 원본 인벤토리의 고정 ID/위치로 식별하고 별도 보고한다. 해당 스냅샷은 신뢰 가능한 확정 구매 가격으로 사용하지 않는다.
- `(e^Infinity)Infinity`처럼 비유한 비용 368개는 여전히 직접 시뮬레이션을 금지한다.
- 955개 정적 비용 이외에 함수로 등록된 비용 58개는 원본 실행 시 필요한 상태/인자를 검증하기 전까지 비용값을 임의 생성하지 않는다.

`tools/runtime-snapshot-compare.cjs`는 후보 ID·필드 구성·출처·버전·연결을 **엄격하게** 비교한다. 표본 수치 체크포인트의 기계 오차와 엔진에서 관측한 소수 가수 차이는 구분해 표시한다.

## 실행 명령

```sh
python tools/fetch_evidence.py tpt --directory ../work
python tools/fetch_evidence.py dd --directory ../work
python tools/fetch_evidence.py shark --directory ../work
python tools/fetch_evidence.py imr --directory ../work
node --test tools/runtime-snapshot-compare.test.cjs
node --expose-internals games/tpt/test.cjs
node --expose-internals games/dd/test.cjs
node --expose-internals games/dd/miner-bulk-sweep.cjs
node games/shark/analyze.cjs --verify-source
node games/imr/analyze.cjs --verify-source
```

AD는 별도 고정 커밋의 npm 의존성을 사용하는 재현 명령을 `games/ad/README.md`에 기록했다.

**주의:** `--verify-source`는 런타임의 고정 자료와 대표 공식 검증을 수행하지만 느린 전체 부분 성장 궤적은 실행하지 않는 CI용 모드다. 기존 `analyze.cjs` 기본 모드는 여전히 성장 모델의 별도 재현 용도다.
