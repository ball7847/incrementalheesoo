# 원본 The Prestige Tree 1.3.1: 28계층 리셋 근거 교차 감사

실행: `python -m balance.tpt_reset_evidence --output /tmp/tpt-reset-evidence.json`

프로젝트에 이미 저장된 **배포 SHA 고정 원본 코드로 생성한** 다음 자료를 교차 검사한다.

- `games/tpt/all-reset-effect-map.json`: 원본 doReset 28개 AST 함수 선언, 조건·keep.push 후보·직접 player 쓰기·source line.
- `games/tpt/five-layer-reset-samples.json`: 최초 5개 doReset 직접 호출 1,040개 주입 상태/리셋 주체.
- `games/tpt/other-reset-callbacks-samples.json`: 다른 10개 doReset 직접 호출의 기록 630건.
- `games/tpt/remaining-reset-callbacks-samples.json`: 마지막 13개 doReset 원본 VM 직접 호출 936회.
- `games/tpt/early-integrated-rowreset-samples.json`: 초기 8개 계층에 대해 원본 rowReset + doReset + layerDataReset을 결합한 24개 전후 상태 시나리오.

**28 = 5 + 10 + 13**이 출처·원본 함수 시작행·레이어 ID까지 일치하는지 확인한다. 원본 layers.js 파일의 SHA `4dcf86048b79881113ff3ccef01d14c2a34876d10a19eb57a669b5ebd8445f04`를 출처 식별자로 사용한다. 이는 저장소의 이미 확보된 JSON 감사이며 현재 웹 배포에서 원본을 새로 내려받아 다시 실행한 검증은 아니다.

산출물은 28계층 모두 소스 내 reset 콜백을 가지고 제어된 VM 상태에서 한 번 이상 **직접 호출되었다는 증거**와, 실제 rowReset 전체 전후 상태를 샘플링한 **초기 8계층** 범위를 분리한다. 모든 28계층의 실제 도달 가능한 플레이 환생/저장 결과/조건부 보존이 확증되었다는 뜻이 아니다. 원본 `keep.push` 표현은 실제 상태에서 항상 유지되는 규칙이 아니라 조건부 후보이며, 자동으로 범용 스키마에 변환하지 않는다.

후속: 28개 callback의 특정 guard 조건 및 원본 경계 샘플을 상태 의존 reset/keep 명세로 수작업 확정하고, P2 reset 보존 행렬과 비교할 *대표 원본 사건*을 구성한다. E4/M3/원본 전체 게임 및 자동 밸런스 적격 증명에는 사용하지 않는다.
