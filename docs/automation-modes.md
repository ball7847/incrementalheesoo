# 합성 자동화 방식 확장

기존 paid + activation_interval 기본값을 유지한다. acquisition=free_unlock은 조건 충족시 비용 없이 소유권을 부여하며 auto_purchase=false에서도 작동한다. activation은 기존 auto_activate 정책에 따른다. clock=tick_phase는 interval/step 정수 주기의 phase_ticks (0 이상, 주기 미만)에 실행한다. 활성화 시 해당 위상과 일치하면 동일 틱 실행한다. 기본 activation_interval은 활성화 후 한 간격 대기한다. 초기화로 소유권을 잃으면 다시 조건/위상을 평가한다. 이는 CE/IMR 등의 차이에서 도출한 합성 설계 선택지이며 원본 구현 복제나 현실 시간 모델이 아니다. 기존 유료 자동화 형식과 정규화 결과를 유지한다.

검증: python -m unittest discover -s tests -p 'test_automation_modes.py' -v
