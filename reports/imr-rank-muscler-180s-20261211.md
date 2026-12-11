# IMR Rank/Muscler 180초·7정책 원본 VM 확장 (2026-12-11)

## 고정 원본과 재현 범위

원본 [Incremental Mass Rewritten](https://github.com/MrRedShark77/incremental-mass-rewritten/tree/be018c7d0864c3a9710724ee287075b9a479a822) 파일 해시를 확인한 뒤 `boot('imr')`, 원본 `getPlayerData/updateTemp/calc/updateRanksTemp/RANKS.reset('rank')/BUILDINGS.buy('mass_1')`로 **20Hz×180초·7개 가상 정책**을 재실행했다. [실행 코드](../games/imr/rank-muscler-investment-180s-probe.cjs), [원본 정기 체크포인트·구매 이벤트 고정 JSON](../games/imr/rank-muscler-investment-180s-samples.json).

90초·기존 5개 정책의 모든 10초 정기 체크포인트 Decimal 문자열과 구매 이벤트를 기존 원본 90초 JSON과 직접 대조하여 동일성을 검증했다. 새로운 2회/5회 정책은 비교 기준과 첫 Rank5.05초를 공유한다. 기존 `player.quotes.push(1)` 가상 초기 조건은 유지한다. **M2 원본 함수 부분 VM 정책**이며 정상 브라우저/전체 게임 경로/인간 행동은 검증하지 않았다.

## 180초 원본 결과

| 정책 | 첫 Rank | Muscler 추가 구매 시점 | 180초 Mass | Mass/s |
|---|---:|---|---:|---:|
| 아무것도 구매하지 않음 | 없음 | 없음 | 360.00 | 2 |
| Rank만 | 5.05초 | 없음 | 174.95 | 1 |
| Rank+Muscler1 | 5.05초 | 15.05초 | 329.90 | 2 |
| Rank+Muscler2 | 5.05초 | 15.05·22.60초 | 472.30 | 3 |
| Rank+Muscler3 | 5.05초 | 15.05·22.60·30.10초 | 599.70 | 4 |
| Rank+Muscler5 | 5.05초 | 15.05·22.60·30.10·38.55·48.65초 | **788.125** | 6 |
| Rank 10초 지연+Muscler3 | 10초 | 20·27.55·35.05초 | 579.90 | 4 |

180초의 구매 정책 중 가장 높은 미소비 Mass는 5회 구매였지만, 이것이 전체 게임의 최적 전략이라는 의미는 아니다. 방치 정책은 Rank 해금 상태가 다르므로 동일 효용 비교에서 제외한다.

### 목표 시점에 따른 최고 잔액 정책: 10초 관측 분해능

동일한 첫 Rank5.05초 정책(0·1·2·3·5회)만 후보로 선택하면 10초 단위 시각에서의 최고 잔액 정책은 다음과 같이 변한다.

| 관측 시각 | 최고 잔액 전략 |
|---|---|
| 10·20초 | Muscler 0회 |
| 30초 | Muscler 1회 |
| 40·50초 | Muscler 2회 |
| 60·70·80초 | Muscler 3회 |
| 90~180초 (10초 간격 관측) | Muscler 5회 |

위 전환은 **10초 간격의 관측 시각에서만** 검증된 결과다. 정확한 교차 시각을 이 자료로 추정하지 않는다. 기존 90초·3정책 1초 해상도 분석과 모집단(3개 vs 5개 정책)이 다르므로 두 정책 순위를 합산하지 않는다.

원본 20Hz의 Rank-only 대비 최초 잔액 역전은 Muscler1/2/3/5회에서 각각 **25.10초·31.35초·38.45초·38.45초**다. 5회 정책의 38.45초 역전은 4·5번째 추가 구매 *이전*의 경로가 3회 정책과 같다는 뜻이다. 구매 5회 전체의 투자비 회수 시간이 아니다.

## 검증 명령

```sh
python tools/fetch_evidence.py imr --directory ../work
node games/imr/rank-muscler-investment-90s-probe.cjs --check
node games/imr/rank-muscler-investment-180s-probe.cjs --check
```

원본 정책을 90초에서 이어 재생한 것이 아니라 fresh 원본 VM에서 처음부터 180초 실행했다. 같은 90초 구간의 기존 자료와 대조한 재현 검사이며, 브라우저 독립 참조나 실제 사용자 샘플이 아니다. 7개 정책을 기존 레지스트리의 14개 성장 구간·72정책에 자동 중복 등록하지 않고 별도 원본 실험으로 유지한다.
