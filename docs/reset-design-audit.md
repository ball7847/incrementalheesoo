# 다중 정책 환생 보존·보상 감사

`python -m balance.reset_design_audit balance/examples/reset-design-audit.json`

각 합성 후보·정책에서 실제 발생한 scheduled/automatic reset의 **게임초, 보상, 초기화 대상, 보존 조건의 직전 상태, 직후 상태**를 기록한다. 같은 시간에 두 개의 환생을 실행하는 경우에도 실제 순서에 따라 각각 비교한다. 초기화 보상은 재화별 누적하되 리셋으로 잃은 금액과 구별한다. 재화 원장 보존 검수가 통과해야 실행 성공으로 처리된다.

실행 불가, 명세가 빠진 정책, 자원 초과는 `transitions:null`로 남긴다. 실행됐으나 환생이 실제 일어나지 않은 경우만 `[]`가 된다. 고정 틱과 안전한 이벤트 점프의 환생 관측을 동일하게 검증한다.

`python -m balance.structural_web_app --port 8766` 후 '합성 환생 보존·보상 정책 비교'에서도 조회 가능하다. **원본 게임의 플레이어 환생 시각이나 실제 보존 규칙을 인증하는 자료가 아니다.**
