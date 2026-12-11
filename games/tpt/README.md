# Prestige Tree Rewritten 1.3.1

JavaScript 대조 기준은 [공식 웹 배포](https://jacorb90.me/Prestige-Tree/)와 [고정 원본 커밋](https://github.com/Jacorb90/Prestige-Tree/tree/cec9198c8ce9a5c6d107179871cbe84fab92ae0d)이다. 파일별 출처 해시는 [조사 기록](../../sources/deployment-evidence.json)에 있다. Classic은 별도 버전 후보로 유지한다.

## 발견 범위

[콘텐츠 후보](inventory.json) 531건은 등록 코드에서 식별한 항목이다. 레이어·표시 계층 31건, 업그레이드 172건, 마일스톤 85건, Buyables 52건, 챌린지 9건, 업적 80건, 기타 레이어 내부 항목 61건, softcap 및 static scaling 41건이다. 같은 형식에 포함된 시스템 식별자·UI 정의가 있어 후보 수와 실제 콘텐츠 모집단은 구분한다.

- 각 후보에는 게임·버전·레이어를 포함하는 안정적 ID와 배포 파일·줄 범위·SHA-256을 넣었다. 리터럴 비용과 기본값은 정적으로 추출했고, 런타임 계산 필드는 `dynamic`으로 표시했다.
- `branches`는 표시 트리의 연결선이다. 실제 선행 조건은 `layerShown`, `canReset`과 업그레이드·마일스톤 콜백의 합성 조건으로 확인해야 한다. 예를 들어 Prestige를 열면 Boosters와 Generators가 표시되며, Enhance의 표시 조건은 양쪽 해금이다. [레이어 등록](https://jacorb90.me/Prestige-Tree/js/layers.js)
- [검증 레코드](records.json) 12건 중 8건이 공식이다. 소스의 11개 입력·결과 비교가 통과했다. 후기 레이어 콜백, 일괄 구매 및 전체 리셋 분기의 교차 검증은 후속 작업이다.

## 경제 및 리셋의 상호작용

[레이어 연결 그래프](progression.md)는 배포가 선언한 시각적 연결선을 표시한다.

새 게임은 Points 10으로 시작한다. 첫 Prestige 리셋은 기본 1 Prestige Point를 주고 Points를 0으로 재설정한다. Begin은 초기 비용 1 Prestige Point로 Point 생산 1/s를 시작한다. 레이어별 조건을 거쳐 적용되는 마일스톤과 업적은 하위 업그레이드의 보존 여부를 바꾼다. [초기 상태와 생산](https://jacorb90.me/Prestige-Tree/js/mod.js) · [Prestige](https://jacorb90.me/Prestige-Tree/js/layers.js) · [리셋 엔진](https://jacorb90.me/Prestige-Tree/js/game.js)

일반계층은 자원 대비 요구량의 거듭제곱에 배율을 곱한 뒤 최종 거듭제곱을 적용한다. 정상 gain softcap 두 개와 계층별 분기가 뒤따르며 내림은 마지막에 한다. 일괄 Static 리셋은 현재 보유량을 빼기 전에 연속 재화 값을 softcap한다. 비용 계산은 이 scaling을 역순으로 적용한다. `canReset`은 Static의 실제 승인 임계값을 검사한다. Normal의 다음 가격 역산 코드에는 Enhance 전용 `epGain` 역변환이 없어, 후기 진행에서 그 차이를 감사해야 한다. [리셋 엔진](https://jacorb90.me/Prestige-Tree/js/game.js) · [수치 제한](https://jacorb90.me/Prestige-Tree/js/sc.js)

### 오프라인 단위 불일치

`load()`는 오프라인 잔량에 경과 **초**를 더한다. 설정상 오프라인 한도는 1시간이지만, 게임 틱은 `offlineLimit × 3,600,000`을 같은 잔량의 한도로 쓴다. 따라서 코드의 수치상 잔량 한도는 3,600,000초다. 원본 틱을 7,200초 잔량과 50ms 온라인 경과로 실행했을 때 720.05초가 처리되고 잔량은 6,480초가 됐다. 저장 로드부터 화면까지 포함하는 종단 테스트는 남아 있다. [저장 로드](https://jacorb90.me/Prestige-Tree/js/utils.js) · [게임 틱](https://jacorb90.me/Prestige-Tree/js/game.js) · [설정](https://jacorb90.me/Prestige-Tree/js/mod.js)

## 부분 시뮬레이션

동일 수치 엔진에서 무효과 상태의 초기 2회 Prestige만 모델링한다. 가정은 온라인, 50ms 고정 틱, 즉시 리셋 또는 5초 뒤 행동이다. 즉시 전략에서 첫 리셋과 Begin은 0초, 두 번째 리셋은 10초다. 5초 대기 전략은 각각 5초와 15초이며, 방치 전략은 15초 안에 리셋하지 못했다. 상위 계층, 보너스, UI 지연 및 오프라인 소요 시간은 모델 범위 밖이다.

```sh
python tools/fetch_evidence.py tpt
node --expose-internals games/tpt/source-audit.cjs
node --expose-internals games/tpt/verify.cjs
node --expose-internals games/tpt/simulate.cjs '{"strategy":"immediate","horizon":15,"dt":0.05}'
node --expose-internals games/tpt/test.cjs
```

저장소의 형제 디렉터리 `work`에 배포 파일 캐시가 필요하다. `MINING_SOURCE_DIR`로 대체 캐시를 지정할 수 있다. 파일명은 `tpt-live-js_layers.js` 방식이며 배포 경로의 슬래시를 밑줄로 바꾼다. 감사 도구는 Node 내장 Acorn을 사용하며 파싱과 실행 전에 기록 SHA-256을 확인한다. 테스트 VM에는 DOM·브라우저 저장·실제 시간 흐름이 포함되지 않는다.

## 동적 콜백 위치와 참조 지도

[고정 배포 AST 분석](../../reports/tpt-callback-dependency-audit-20261210.md) · [전체 JSON](callback-dependency-samples.json) · `node --expose-internals games/tpt/callback-dependency-probe.cjs --check`. layer 선언 31개 안에 있는 함수/메서드 2,116개와 관련 헬퍼 참조 1,165건을 확인했다. 효과의 실제 함수 호출이나 최종 해금 여부의 전수 검증은 아니다.

## layerShown 함수 직접 대조

[초반 15계층·7조건의 105개 Boolean 실행 결과](../../reports/tpt-layer-shown-runtime-20261210.md) · [고정 스냅샷](layer-shown-runtime-samples.json) · `node --expose-internals games/tpt/layer-shown-runtime-probe.cjs --check`. 이는 도달 가능성·실제 UI 종단 테스트가 아닌 원본 함수의 개별 상태 실행이다.

## 전체 31개 layerShown 실행

[31계층×17조건=527개 결과](../../reports/tpt-all-layer-visibility-20261210.md) · [고정 JSON](all-layer-shown-samples.json) · `node --expose-internals games/tpt/all-layer-shown-probe.cjs --check`. 기존 15계층 실험과 교차 대조했다. 계층 UI 표시 판정만을 검증하며 리셋 가능·정상 플레이 도달을 주장하지 않는다.

## 보존·초기화 콜백 직접 실행

[p/t/e/s/m 원본 doReset 1,040회 보존 행렬](../../reports/tpt-reset-retention-matrix-20261210.md) · [고정 결과](five-layer-reset-samples.json) · `node --expose-internals games/tpt/five-layer-reset-probe.cjs --check`. 이는 `layerDataReset` 호출/keep 목록을 기록한 실험이며 전체 저장 상태 변화는 미검증이다.

## Space 실제 필드 보존 경계

[원본 4개 함수 결합 8개 상태](../../reports/tpt-space-integrated-reset-20261210.md) · [고정 JSON](space-real-reset-samples.json). q2 보유+q/h 리셋에서 `spent`와 `buyables`은 보존되지만 `spentOnBuyables`은 0으로 초기화된다. 고정 원본의 alwaysKeep 목록과 초기화 함수를 실행했고 구매 레지스트리는 축소해 주입했다.

## 전체 28개 doReset AST 구조 지도 (2026-12-11)

[원본 28개 계층 reset 메서드](../../reports/tpt-all-reset-effect-map-20261211.md) · [함수별 호출·상태 쓰기 원본 위치 JSON](all-reset-effect-map.json) · `node --expose-internals games/tpt/all-reset-effect-map.cjs --check`. 모든 28개에 layerDataReset 호출 구문이 있고 18개에 keep.push가 있으며, 13개 콜백은 player 필드를 직접 수정한다. **정적 소스 감사**로 나머지 23개 함수의 실제 실행을 증명하지 않음.

## 10개 추가 리셋 함수 직접 호출 (2026-12-11)

[원본 10개 doReset × 9개 리셋 주체 × 7개 조건 = 630회](../../reports/tpt-other-reset-callbacks-20261211.md) · [고정 JSON](other-reset-callbacks-samples.json) · `node --expose-internals games/tpt/other-reset-callbacks-probe.cjs --check`. 238회 layerDataReset 호출, 보존 목록 51회, id의 조건부 `addPoints('id',4)` 4회를 기록. 전체 28개 도출 중 직접 실행 시험은 기존5+추가10=15개 콜백에 한정된다.

## 나머지 13개 doReset 콜백도 직접 실행 (2026-12-11)

[원본 13개 콜백 × 12개 리셋 주체 × 6조건 = 936회](../../reports/tpt-remaining-reset-runtime-20261211.md) · [전후 필드 관측 JSON](remaining-reset-callbacks-samples.json) · `node --expose-internals games/tpt/remaining-reset-callbacks-probe.cjs --check`. 전체 소스 선언 doReset 28개 모두를 이제 한 번 이상의 원본 VM 직접 호출로 검증했으나 `layerDataReset`은 해당 테스트에서 스파이로 대체한다. 따라서 UI·rowReset·전체 저장 파일로 전달되는 최종 상태는 별도 검증 대상이다.

## 초기 8계층 rowReset·최종 필드 원본 통합 (2026-12-11)

[원본 rowReset→8개 계층 doReset→실제 layerDataReset 연쇄 24개 상태](../../reports/tpt-early-integrated-rowreset-20261211.md) · [원본 전후 24개 JSON](early-integrated-rowreset-samples.json) · `node --expose-internals games/tpt/early-integrated-rowreset-probe.cjs --check`. 원본 rowReset 72회, 원본 개별 doReset 192회, 실제 layerDataReset 162회. **최종 필드 값**까지 기록하지만, 정상 플레이·전체 doReset 진입·28개 계층 전체 rowReset·저장 복귀는 미검증.

## 최초 Prestige 원본 요구·보상·리셋 진입 (2026-12-11)

[고정 원본 getResetGain+canReset+doReset+소프트캡 통합 11개 상태](../../reports/tpt-first-prestige-native-boundaries-20261211.md) · [11개 전후 값](first-prestige-native-gates-samples.json) · `node --expose-internals games/tpt/first-prestige-native-gates-probe.cjs --check`. P 요구 Points10, 10→P1, 40→P2, 90→P3, 1000→P10; 총 11개 상태에서 8개 성공·3개 미달. **원본 도달 시간/정상 플레이 경로·전체 부수효과는 아직 미검증**.

## 최초 P→p11→두 번째 P 성장 연쇄 (2026-12-11)

[원본 출발 10 Points·최초 P1·실제 p11 비용1P 및 구매·기본 Point/s·반복 P 통합 보고서](../../reports/tpt-p11-two-prestige-cycle-20261211.md) · [고정 결과](first-p11-two-prestige-samples.json) · `node --expose-internals games/tpt/first-p11-two-prestige-probe.cjs --check`. 원본 생산·구매·P 진입을 연결한 25초×5정책, 둘째 P 10/12/15초와 구매안함 미도달. 고정 0.5초 스케줄러와 다른 계층 미해금 상태 주입이므로 **정상 UI 플레이 시간/M3 아님**.

## 최초 Prestige→p11 시계 간격 민감도 (2026-12-11)

[고정 원본 p11 경로 5정책 × 0.05/0.1/0.5초 = 15개 재실행](../../reports/tpt-p11-clock-sensitivity-20261211.md). 0.05/0.5초는 두 번째 P 10/12/15초, 0.1초는 10.1/12.1/15.1초(미구매는 미도달). [원본 결과 JSON](first-p11-clock-sensitivity-samples.json) · `node --expose-internals games/tpt/first-p11-clock-sensitivity-probe.cjs --check`. 가상 스케줄러의 수치 민감도 실험이며 브라우저/M3 인증 아님.

## p11 첫 반복 Prestige 0.1초 지연의 Decimal 원인 (2026-12-11)

[원본 `break_eternity.js`로 직접 재현한 생산 적립/경계 판정](../../reports/tpt-p11-decimal-grid-boundary-20261211.md) · [관측 JSON](p11-decimal-grid-boundary-samples.json). 기본 1 Point/s·요구량10에서 0.1초×100틱 적립 결과가 `9.99999999999998`이라 구매 판정은 101틱/10.1초에 통과; 0.05초×200틱은 10.000000000000007, 0.5초×20틱은 10. 별도 UI/전체 성장 경로 없는 E2/M1 수치 경계 근거다.
