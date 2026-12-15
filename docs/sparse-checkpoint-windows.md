# 원본 게임 모든 구매시각 재현 대신: 관측 체크포인트의 해금 구간 추론

`python -m balance.sparse_checkpoint_windows balance/examples/sparse-checkpoint-windows.json`

게임 중 중요한 시간대만 관찰해도 **최초 레이어 해금, 자동화 해금, 최초 엔딩, 3회 환생 도달**의 시간 **구간**을 기록할 수 있다. 반드시 같은 시간축에서 checkpoint를 입력한다. 첫-ever 해금/마일스톤 Boolean과 누적 환생 횟수만 지원하며, 이미 달성한 최초 해금을 이후 거짓으로 돌리거나 누적 횟수를 감소시키는 관측은 입력 오류 처리한다.

이벤트 시간의 통계적 보간은 하지 않는다. 마지막 미발생 시각이 `a`이고 첫 발생 확인이 `b`라면 **(a, b]**, 끝까지 발생하지 않으면 **오른쪽 검열**, 현재까지 관측하지 않았다면 **양쪽 무경계**다. 정확한 업그레이드 구매시각을 계산하거나 추정하지 않는다. 소스의 게임초·calc tick·realTimePlayed ms·현실 wall 초를 서로 자동 변환하지 않는다.

예시의 28일=2419200초는 **가상의 checkpoint 구성**으로, 사용자가 실제 Shark를 28일 동안 플레이했다는 사실 외에 개별 구간의 실측 데이터를 주장하는 것이 아니다. 원본 해금시각이 필요하면 게임 원본 소스/런타임 기록 또는 사용자 실제 저장 스냅샷의 근거를 함께 수집해야 한다.

테스트 `python -m unittest discover -s tests -p 'test_sparse_checkpoint_windows.py' -v`.
