# 환생 후 생산률 복구시간 (합성 게임초)

이 감사는 **환생 직전 모델 유효 생산률**과 후속 시뮬레이션 틱의 동일 재화 유효 생산률을 대조한다. 생산률은 생산기 레벨·배율·재화 연동·소프트캡·현재 마일스톤 보정이 반영된 *초당 명목 모델 생산률*이다. 재화 하드캡 또는 구매로 인해 실제 잔액에 적립된 속도는 **측정하지 않는다**.

각 실제 환생 시점의 사전 생산률을 저장하고, 후속 틱에서 그 값 이상이 처음 관측된 game seconds를 기록한다. 이미 같은 생산률인 경우 복구시간 0, 다음 환생 전 미도달은 `censored_by_next_reset`, 마지막 관측 종료까지 미도달은 `right_censored_at_horizon`; 사전 생산률이 0이면 비교 불필요(`no_positive_pre_reset_rate_baseline`)로 둔다. 이벤트 점프가 생산률 변경을 지나치지 않도록 런타임 실제 생산률 계산을 공유하며 고정/가속 정확 일치를 별도 테스트한다.

`post_reset_production_rate_recovery`는 정책 포트폴리오, 합성 환생 보고서, 구조 CLI 및 전체기간 동등성 검사에 포함된다. 원본 게임 플레이에서 실제 생산력 회복을 관측한 것이라고 간주하지 않는다. 실제 Shark 플레이 현실 28일과 게임초를 혼동하지 않는다.

실행: `python -m unittest discover -s tests -p 'test_reset_production_rate_recovery.py' -v`.
