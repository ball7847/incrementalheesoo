# 통합 성장구조 설계 포트폴리오 (A/B/C)

## 실행
```sh
python -m balance.structural_design_portfolio balance/examples/structural-design-portfolio.json --output /tmp/portfolio.json
python -m unittest discover -s tests -p 'test_structural_design_portfolio.py' -v
```

기존 synthetic lifecycle 엔진에 **기존 정의 변경(A), 신규 콘텐츠 추가(B), 혼합(C)** 후보를 연결한다. baseline을 동일하게 비교하며, baseline이 적격이고 가장 우수하면 그대로 추천할 수 있다. 전체 후보가 부적격이면 null. 후보의 완전한 정의는 사용자가 제공한다. 이 PR은 원본 데이터 또는 사용자 게임의 확정 규칙을 변경하지 않는다.

- 후보 변경 대상: currencies/actions/milestones/layers/automations/resets. 정의 전체 교체 또는 추가. 동일 객체 중복 변경·no-op·미지원 필드 거부.
- 정책: 명시적 자동 구매/활성 및 수동 구매/환생 일정. 후보에만 존재하는 예약 대상이 baseline에 없으면 ineligible로 보고. 원본의 자율 환생 정책을 구현한 것은 아니다.
- 목표: 정책별 지정 사건의 N번째 발생 시각, 또는 N-1→N회 예약 환생 간격. 양방향 허용 오차. 존재하지 않는 콘텐츠, 기간 내 미관측, 실행 실패를 분리.
- 결과: 모든 정책의 목표 충족 시만 적격. 총 절대 시간오차 최소화 / 정책 중 가장 낮은 종단 재화 최대화의 Pareto. 추천 후보와 실행 가능한 scenario, 정책별 기준 대비 변화 제공.
- 제거 실험: 변경 하나를 되돌려 평가. 신규 콘텐츠 의존성을 깨면 invalid_counterfactual_dependency; 임의로 연결 규칙을 삭제하지 않는다. 측정되지 않은 시간차는 null.
- 예산: 후보 최대12, 후보 변경 최대8, 정책 최대4, 목표 최대24, 전체 정책 실행 최대100, 예약 평가 최대300000, 실행당 사건 최대10000. 실제 실행 예산 초과는 budget_exhausted로 적격 제외.
- 엄격 게이트: automatic_balance_ready=false, original_game_parity_verified=false, new_content_user_approved=false, 인간 조작시간/절약 클릭 null.

## 검증 및 잔여 범위
예제는 synthetic ore/miner/automation 경제이며 실제 6게임 중 하나가 아니다. 테스트는 A/B/C, 반복 환생 간격, 의존성 제거, 예산, 미관측, 고속/고정틱 비교, 원본 인증 비승격을 다룬다. 실행 결과 및 CI는 해당 PR의 최신 HEAD에서 확인한다.

다음 작업: 자동화/마일스톤/레이어 후보 자체를 제한된 명시적 문법으로 생성해 portfolio에 공급; 실제 원본 시스템의 source-tagged 규칙 지원 검증; 자율 환생 정책; 3레이어 장기 통합 검증. 전체 게임 설계 및 원본 패리티 미완성.
