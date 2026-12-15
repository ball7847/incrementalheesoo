# TPT 원본 31개 layerShown × 17가지 주입 상태 — UI 표시/해금 근거 분리

`python -m balance.tpt_layer_visibility --output /tmp/tpt-layer-visibility.json`

원본 SHA 고정 `games/tpt/all-layer-shown-samples.json`의 31개 실제 `layerShown` 함수 × 주입 상태17개 = 527 Boolean 값을 계층별로 분류한다. 선언한 `games/tpt/layer-topology.json`의 정적 노드와 연결해 원본 source line/row/category를 추가한다. 레이어/표시 조건 31개와 선언 그래프 노드 수는 다를 수 있다.

- fresh 주입 상태: 원본 callback 결과에 p가 보이고 b는 안 보인다.
- p_only 주입 상태: 원본 callback 결과에 b와 g가 보인다.
- 각각은 **주입된 save 상태에서 UI 표시 판정**일 뿐, p 구매 이후 자동으로 자원을 지급하는지, 해당 save 상태가 실제 게임에서 도달 가능했는지, 언제 레이어가 해금되는지, reset이 가능한지를 보장하지 않는다.
- UI topology의 `branch` 엣지는 배치·연결선일 수 있다. 이를 조건식 `requires`로 자동 번역하지 않는다.

각 계층의 `visible_in_injected_cases`·`not_visible_in_injected_cases`, source 행, topology 정보와 17개 원본 주입조건을 반환한다. 게임시간 해금 시각은 모두 `null`, 실제 플레이 가능 여부도 `null`로 둔다. 31개 모두의 전체 성장 플레이나 상위 리셋 검증을 주장하지 않는다.

다음은 실제 원본 `canReset`·`requires`·`layerShown`·`unlocked`를 통합한 대표 시각별 원본 관측을 만든 뒤에만 범용 `Layer`의 조건과 해금 사건으로 연결. E4/M3/자동밸런스 적격 불변.
