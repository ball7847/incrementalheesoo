# 성장구조 설계 JSON 패키지 독립 재실행 감사

`python -m balance.structural_design_package balance/examples/structural-design-package.json --output /tmp/qualified-structure.json`
`python -m balance.structural_design_package_audit /tmp/qualified-structure.json --output /tmp/replay-check.json`

사용자가 지정한 28가상일 4레이어 합성 모델의 **선정 설계안 패키지**에 저장한 전체 경제·레이어·환생·마일스톤·자동화와 정책 입력을 다시 해석하고, 별도 게임 시뮬레이션으로 8개 목표 관측시각 및 절대오차·환생 수를 재계산한다. 동일 합성 시뮬레이터를 다시 실행하는 계약 검증이며 다른 원본 게임 관측과의 대조가 아니다.

출처/승인 필드에 source provenance와 승인값을 허위로 채워넣으면 입력 거부. 이미 저장한 목표 사건시각을 변조하면 mismatch를 보고한다. 합격 후보의 미관측·불합격도 성공 취급하지 않는다. Replay 제한 4개 정책, 100M tick horizon, 최대100k 가속 평가/정책. 실제 CPU wall-time hard timeout은 제공하지 않는다.

`python -m unittest discover -s tests -p 'test_structural_design_package_audit.py' -v`.
