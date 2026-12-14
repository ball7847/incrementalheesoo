# 원본 브라우저 기반 성장 목표 조건 검색

이 도구는 이미 병합된 [IMR Rank/Muscler 원본 여섯 정책](../games/imr/rank-muscler-dom-100s-summary.json)과 [DodecaDragons Gold/Miner/Dragon 원본 다섯 정책](../games/dd/fresh-miner-dragon-600s-summary.json)의 [2목표 비교 파생 JSON](../growth-models/native-policy-frontiers.json)만 읽는다. **원본 게임을 새로 실행하거나 게임 수치를 외삽하는 시뮬레이터가 아니다.**

## 질의 예시

```sh
python growth-models/native_goal_query.py --game dd --constraint 'first_dragon_seconds<=150' --constraint 'terminal_currency>=2000'
python growth-models/native_goal_query.py --game imr --constraint 'terminal_currency>=300' --constraint 'terminal_production>=5'
```

첫 번째 질의는 DD 원본 실험에서 **Dragon을 150 게임초 이내 해금**하고 **600 게임초 잔액 Gold를 2,000 이상** 유지한 고정 정책을 찾는다. 관측 기준을 충족하는 정책은 `miner-one`이다. 두 번째는 IMR 원본 실험에서 **100 게임초 이후 Mass 300 이상·Mass/s 5 이상**을 모두 관측한 `rank-muscler-5` 정책을 찾는다.

`unknown_censored`는 관측 구간에 목표 이벤트가 없거나 그 시각을 측정하지 못했음을 의미한다. 값을 `Infinity`로 취급하거나 실행 불가라고 단정하지 않는다. `observed_outside`는 지정한 관측 목표를 기준으로 해당 정책이 조건을 만족하지 못했다는 뜻이다. **복수 조건 중 관측된 실패 조건이 있으면 일부 미관측 조건이 있어도 observed_outside로 분류**한다.

지원 목표는 **DD 첫 Dragon 게임초 최소화, 600초 종료 Gold 최대화**, **IMR 100초 종료 Mass 및 Mass/s 최대화**다. 정책별 수동 명령 총량, 자동화 비용, 저장·오프라인 효과, 사람 플레이 시간은 동일 조건으로 통제되지 않았으며 글로벌 전략 최적성을 의미하지 않는다. `automatic_balance_ready`는 false, M2 분류는 유지한다.

검증: `python -m unittest tests/test_native_goal_query.py` 또는 `python -m unittest discover -s tests -v`. [공통 지표 계약](../comparisons/metric-contracts.md)을 적용한다.
