# Shark 독립 브라우저 참조 — 실행 전 계획

원본 7c4003568bc62e070cb35e612674efce9ee2ef90의 배포 대조 56개 파일 SHA-256을 검증하고 공식 HTML을 Chromium에서 실행한다. VM harness를 사용하지 않으며 player 상태 주입, 원본 함수 대체, 원본 파일 편집은 금지한다.

- 초기 320초 s1 120초 중단/s2 1회 정책을 동일 10Hz 행동 예산으로 적용한다.
- 10Hz 참조와 원본 30FPS 간격에 대응하는 정수 ms 30Hz 참조를 분리한다. Date.now 및 loop 타이머의 외부 시간 공급만 제어한다. 실제 사람의 벽시계 플레이가 아니다.
- 브라우저의 원본 loadGame, loop, updateHTML, calc 및 DOM 구매 클릭을 사용한다. UI 표시 지연으로 버튼이 보이지 않으면 다음 행동까지 기다린다.
- 33개 체크포인트와 기존 VM 결과를 대조한다. 차이는 누락하지 않고 기록하며, 허용치 1e-8을 변경하지 않는다. 오류나 불일치는 진단 자료로 남긴다.
- CI에서 결과 JSON을 artifact로 보존한다. 성공과 비교 결과를 확인하기 전에는 이 문서를 관측 결과로 사용하지 않는다.
- 이 실험은 첫 Prestige까지 연결되지 않는다. M3 및 자동 밸런스 적격은 부여하지 않는다. 다음은 정상 초기 브라우저 경로의 첫 Prestige/리셋과 반복 주기를 확인하는 것이다.

재현: [CI](../.github/workflows/shark-browser-reference.yml) 및 [실행기](../games/shark/browser-reference.cjs).
