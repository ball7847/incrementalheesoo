# Shark 원본 초기 자동화 2종의 실제 경제 상태 변화

정확한 원본 SHA `7c4003568bc62e070cb35e612674efce9ee2ef90`의 `AUTOMATION.shark.trigger()`, `AUTOMATION.su.trigger()`를 원본 VM에서 **하위 구매 함수까지 직접 실행**한다. 앞선 `early-automation-trigger-dispatch.cjs`는 대상 함수만 교체해 호출을 확인했다면, 본 프로브는 교체 없이 원본 Shark 성장/강화 구매가 실제로 재화와 레벨을 어떻게 변경했는지 관측한다.

주입 상태 3개:
1. Fish0, Shark Lv0에서 자동 Shark 성장 함수 호출: 레벨이 증가하지 않아야 한다.
2. Fish 1e9, Shark Lv0에서 자동 Shark 성장 함수 호출: Shark 레벨이 실제 증가해야 한다.
3. Fish 1e9, Shark Lv3에서 자동 Shark 강화 일괄 구매 함수 호출: s1 강화레벨이 실제 증가해야 한다.

자동화 트리거를 직접 실행한 결과와 정확히 같은 초기 상태에서 원본 하위 함수(`upgradeShark(true)` 또는 `buyAllSharkUpgrades([...])`)를 직접 실행한 결과를 비교한다. Fish 감소/유지, Shark 레벨, s1 레벨, 자동화 속도레벨과 ON 토글이 불변인지 검사한다. 기존 `js/features/shark.js`와 `js/features/automation.js` 원본 SHA를 모두 검증한다.

이것은 **주입 상태에서의 원본 경제 함수 부수효과 3건**이다. 원본 전체 `calc(dt)` 실행, 자동화 실제 해금 시점/토글 시점, 다단계 복잡한 마일스톤·환생 상황의 효과, 23개 자동화 전체는 인증하지 않는다. 첫 엔딩 현실 28일과도 무관하다.

재현: `python tools/fetch_evidence.py shark --directory ../work`; `node games/shark/early-automation-economic-effects.cjs`. 기본 `source-and-runtime (shark)` CI에 반영. 최종 범용 시뮬레이터 패리티는 별도 원본 대표 사건 교차 검증 후에만 승인할 것.
