# Prestige Tree Rewritten 계층 토폴로지 (정적 선언)

**분석 버전:** 1.3.1 (`games/tpt/inventory.json`의 원본 버전·SHA 고정).

- 프레스티지 계층: **28개**, row 0~6 총 7단.
- 원본 `branches` 선언의 링크: **45개**.
- 원본 `increaseUnlockOrder` 선언의 링크: **14개**.
- 정적 연결 총합 **59개**. 모든 참조 대상은 28개 계층 내에 존재한다.
- `["h",2]` 같은 원본 배열형 링크는 대상 `h`와 나머지 `qualifier:[2]`로 보존한다. 이 `2`의 게임플레이 의미는 아직 검증하지 않았다.

| Row | 계층 수 |
|---:|---:|
| 0 | 1 |
| 1 | 2 |
| 2 | 5 |
| 3 | 4 |
| 4 | 5 |
| 5 | 6 |
| 6 | 5 |

`games/tpt/layer-topology.json`에는 계층 ID·원문 명칭·row·재화·정적 요구값·코드 증거·동적 콜백 이름 및 두 종류의 링크가 있다.

**한계:** 원본 링크는 프레스티지 초기화 관계, 보상 계산 순서, 실제 해금 조건과 같다고 단정할 수 없다. 이를 완성된 게임플레이 의존 그래프로 사용하기 전에는 `doReset`, `layerShown`, `requires`, `canBuyMax`, `gainMult`, `gainExp`를 원본 함수로 검증해야 한다.

재현:

```sh
python games/tpt/build_layer_topology.py
python -m unittest discover -s tests -p test_tpt_layer_topology.py -v
```
