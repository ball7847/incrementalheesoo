# 2026-12-16 긴 구간 합성 동등성·자동화 단계·환생 회복 인수인계

이 문서는 시점별 스냅샷이다. 실제 상태는 `main` SHA와 각 PR의 HEAD/CI·병합시각을 다시 확인한다.

- PR #279: `balance/full_horizon_parity_audit.py`, 합성 604,800 게임초(60,480개 10초 간격)를 고정 틱/안전 점프로 끝까지 양쪽 실행하며 재화원장·환생·자동화·상태를 정확히 대조. 원본 전체게임 1회차 인증 아님.
- PR #280: 자동화 첫 해금→구매 또는 무료획득→활성화→실제 자동 구매의 시각 관측. 도달하지 않은 단계는 null+우측 검열. 실제 수동조작 대체를 증명하지 않음.
- PR #281: 환생 뒤 삭제된 action 레벨의 첫 복구시간과 다음 환생/시뮬레이션 끝 검열. 생산률·경제 회복시간과 구별.
- PR #282: 전체 기간 정합성 검증을 로컬 웹에서도 지원, 최대 20,000틱 제한. CLI 100,000 고정 평가 예산은 별도.

**병합 순서:** #279→#280→#281→#282. PR별 CI 10개 통과 확인 후 HEAD SHA 동결 병합, 최종 main CI 재확인.

재현:
```
python -m unittest discover -s tests -v
python -m balance.full_horizon_parity_audit balance/examples/full-horizon-weeklong-parity.json
python -m balance.automation_stage_portfolio_audit balance/examples/automation-stage-policy-audit.json
python -m balance.reset_design_audit balance/examples/reset-design-audit.json
python -m balance.structural_web_app --port 8766
node --check web/structural-workbench/app.js
```

원본 6게임 전체 인증 0, 엄격 자동 밸런스 적격 0, 사용자 승인 없는 게임 변경 0. Shark 현실 28일 플레이를 게임초나 최적 시간으로 바꾸지 않는다. 다음 개발은 원본에서 실제 자동화 해금/구매/첫 실행의 동일 정책·시계 관측, 리셋 뒤 생산률 회복, 전체 성장구조 설계 후보의 사용성·기여도 비교다.
