# AI 밸런싱 자료 사용 가능성 감사

분석 기준: 2026-12-10, 여섯 게임 최신 정규화 레코드 **2,430개**. 이 수는 완전성이나 실제 시뮬레이션 투입 가능 건수가 아니다.

| 게임 | 정규화 레코드 |
|---|---:|
| Calculator Evolution | 187 |
| Prestige Tree Rewritten | 543 |
| DodecaDragons | 710 |
| Shark Incremental | 7 |
| IMR | 962 |
| Antimatter Dimensions | 21 |
| **합계** | **2,430** |

## 왜 필터가 필요한가?

같은 `VERIFIED` 레코드라도 무엇이 검증되었는지 다르다.

- `pinned_static_only`: 고정된 선언·상수만 출처에 고정했다. 실제 효과·발동 조건과 다르다.
- `finite_runtime_cost_unvalidated_for_purchase`: 런타임 레지스트리의 유한 비용 *값*만 관측. 최종 구매 비용, 현재 게임 상태, 할인·리셋 검증은 아님.
- `nonfinite_runtime_cost`: 런타임 문자열에 Infinity가 포함됨. 실제 숫자로 변환하거나 밸런스 공식에 자동 대입 금지.
- `formula_with_test_evidence`: 수식과 시험 케이스 정보가 존재. 증거로 의미 있지만 전체 분기·게임의 장기 성장을 증명하지 않음.
- `other_partial`: 그 외 부분 추출. 세부 검증 범위는 각 레코드 원본을 확인.

**현재 `numeric_simulation_ready`, `runtime_effect_verified`, `unlock_verified`가 모두 명시적으로 true인 자료만 자동 밸런스 모델에 반입하도록 제한한다.** 이 기준을 충족하는 레코드는 현재 0개다. 이는 시스템 설계 및 수치 가설에 참조할 자료가 없다는 뜻이 아니라, *게임 전체 재현 검증 완료*를 임의로 주장할 수 없다는 뜻이다.

## 활용 권고

1. ChatGPT는 추출한 원본 수식·패턴을 근거와 함께 *설계 가설*을 만들 때 활용한다.
2. 생산·소비·효과 적용 순서 및 해금 조건은 독립 실행 테스트가 끝난 후 자동 시뮬레이터에 연결한다.
3. IMR 초대형 값은 원본 수치 엔진으로 검증하고, 368개 비유한 출력은 제외한다.
4. 실제 도달 시간은 선택한 구매 정책·틱·초기 상태를 함께 저장해야 한다.
5. 설계안은 시뮬레이터 결과와 실제 플레이 테스트를 모두 통과하기 전까지 확정 밸런스라고 주장하지 않는다.

```sh
python tools/design_readiness_audit.py
python tools/design_readiness_audit.py --json
python -m unittest discover -s tests -p test_design_readiness.py -v
```

이 감사는 검증 기준을 지키기 위한 보수적 도구다. `automatic_balance_eligible: 0`이 전체 게임 시스템을 재구축할 수 없다는 수학적 증명은 아니다.
