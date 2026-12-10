# IMR 런타임 Decimal 비용 스냅샷 감사

분석 기준 커밋 `be018c7d0864c3a9710724ee287075b9a479a822`; 원본 `games/imr/inventory.json`의 공개 배포 JavaScript 런타임 객체 등록 기록을 사용한다.

- 비용 필드가 `{"type": "decimal", "value": "..." }`로 고정되어 있는 레지스트리 엔트리 **955개**를 `games/imr/cost-records.json`으로 정규화했다.
- 함수형 비용 `{"type": "function"}` 58개는 원본 코드를 실행하여 동적 비용을 계산하지 않았으므로 제외한다.
- `kind`는 원본 인벤토리의 업그레이드·연구 구분을 유지한다.
- 각 레코드에 원본 URL, 고정 커밋, SHA-256, 런타임 객체 경로와 비용 문자열을 보존한다.
- 모든 신규 레코드의 `scope`는 `runtime_registry_cost_snapshot`이다. **현재 플레이 상태의 실제 구매 가격·할인 적용·소비 통화·효과·해금·가격 상승 공식·반복 구매 조건을 증명하지 않는다.**
- 원본 코드 및 기존 대표 수식 7개는 변경하지 않았다.
- IMR 정규화 7 → **962**, 6개 게임 기존 1,475 → **2,430** 레코드.

```sh
python games/imr/normalize_costs.py
python -m unittest discover -s tests -p 'test_imr_runtime_costs.py' -v
python database/query.py records --game imr --kind upgrade
python database/query.py audit
```

후속 검증은 원본 `UPGS` 구매 경로를 실행하여 위 비용이 게임 시작시 실제로 쓰이는지, 비용 감소·분기·중첩·초대형 숫자 반올림의 순서를 추적하는 것이다. 이것이 없으면 밸런스 시뮬레이터에 이 값을 그대로 투입할 수 없다.
