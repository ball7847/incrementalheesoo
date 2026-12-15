# CE 원본 자동화 dispatch, CPU 강화 프로그램, 초기화 보존

원본 Calculator Evolution 1.1.37-web, commit `5915cc2917923b8c7c5e646c5304a7ae9db3379f`, 배포 SHA는 `sources/deployment-evidence.json` 및 기존 CE VM 부팅 코드로 확인한다. 원본은 읽기 전용.

## 새로 추출한 규칙
- Quantum 51–57: 보유 및 별도 toggle이 모두 참일 때 동작. q51 프로그램 0~4 구매, q52 Reboot, q53 연구 0~2, q54 연구 3~5, q55 연구 6~7, q56 Quantum, q57 Singularity의 순서.
- 연구 발동은 호출 번호의 modulo: q53 tick%10=0, q54 (tick+1)%10=0, q55 (tick+2)%10=0. 벽시계/게임초의 고정 주기라고 해석하지 않는다.
- 자동화 업그레이드는 Qubit 총량에서 차감하는 것이 아니라 사용량(capacity)을 늘린다. 비용 1/4/10/17/26/86/4000, challenge 3/7에서 두 배. 이미 구입한 자동화 재클릭 시 토글.
- Auto_Upgrader.exe는 별개: shopBought[3]이 활성화 조건, 프로세스 용량 부족 시 다른 프로그램 종료 가능, calcProgram 호출마다 shopBuy(5) 시도. dt=0에서도 발동 가능.
- Reboot와 Quantum의 보존 분기는 Data_Holder, 프로그램 보유 레벨, q61/q65/q66 등의 영향을 받는다. 직접 초기화 전이 직후의 active 상태는 다음 calcProgram의 프로세스 용량 검사를 통과한 상태와 동일하지 않다.

## 실행과 검증 범위
```sh
python tools/fetch_evidence.py ce --directory ../work
node games/ce/quantum-automation-dispatch-probe.cjs
python -m unittest discover -s tests -p 'test_ce_quantum_dispatch.py' -v
```

추가 VM 프로브는 20틱 위상/21개 소유·토글 조건, 21개 비용, 7종 토글, q51 실제 구입, Auto_Upgrader 실제 구매 4조건 및 6개 직접 초기화 상태를 비교한다. 디스패치 downstream 동작은 스텁이며 reset 또는 구매가 실제로 뒤쪽 가드를 변경할 수 있다는 반례를 별도로 제공한다. 실제 CPU 구매와 reset 콜백은 원본 함수 직접 실행이다. 원본 최초 정상 플레이 해금 시간, 자동 연구/환생의 실제 경제 효과, 원본 전체 모델 인증은 아직 아니다. 실행 결과는 해당 PR CI에서 확인.

`balance.ce_quantum_dispatch.project_quantum_dispatch`는 오직 변경 없는 초기 플래그 하에서 호출 대상·순서의 Python 투영이다. 원본의 연쇄 리셋·구매 효과를 실행하거나 초 단위 자동 스케줄로 일반화하지 않는다. 원본 자동화가 유료 일정주기 범용 모델과 다른 중요한 근거다.
