# 성장구조 설계안 JSON 패키지 내보내기

`python -m balance.structural_design_package balance/examples/structural-design-package.json --output /tmp/qualified-structure-package.json`

이미 검증한 A/B/C 합성 설계 포트폴리오에서 **모든 정책의 모든 시간 허용 오차를 통과한 후보만** 게임 기획용 독립 JSON으로 내보낸다. 포트폴리오 최적 후보 또는 `selected_id`로 명시한 적격 후보를 선택한다. 자동 적용, GitHub 업로드, 원본 게임 수정은 하지 않는다. 목표 실패·미관측·미존재 후보는 잘못된 수치라도 실행 가능한 설계 설정처럼 내보내지 않고 `package:null`로 처리한다.

패키지는 전체 합성 경제/구조, 선정한 콘텐츠 변경, 플레이 정책/입력 스케줄, 목표·실제 관측값과 오차, 증거 범위, user_approved=false, applied=false를 보존한다. 승인 전 구현 사양 초안이며 원본 게임 소스 동등성/전역 최적성/현실 28일 플레이 검증을 뜻하지 않는다.

검증 `python -m unittest discover -s tests -p 'test_structural_design_package.py' -v`.
