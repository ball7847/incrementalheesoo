# P9 오프라인 성장구조 타임라인 뷰어

파일: tools/structural-timeline-viewer.html + tools/structural-timeline-viewer-core.js. npm·외부 서버·CDN 없이 동작하는 정적 HTML 인터페이스다. 로컬 PC에 파일을 내려받아 브라우저로 HTML을 열고, 아래 명령으로 생성한 JSON 결과 파일을 선택한다.

```sh
python -m balance.structural_scenario_cli balance/examples/automation-layer-prestige-scenario.json --output timeline.json
```

지원: 전체 게임시간·시뮬레이션 모드·실제 계산 틱·스킵 틱, 최종 재화/강화/레이어/마일스톤/환생 상태, 해금/구매/활성/작동/초기화 사건 타임라인, 사건 종류별 필터, 체크포인트별 재화와 전후 상태.

검증 범위: 이 파일은 **이미 실행된 가상 경제 JSON 결과만 시각화**한다. 원본 게임 코드를 실행하거나 새로운 수치를 생성하지 않는다. 속도 계산이나 원본 전게임 인증을 임의로 하지 않고 입력 JSON의 메타데이터상 `source_game_parity_verified=false`를 명시한다.

보안: 외부 네트워크 요청·라이브러리 없음, 선택한 파일의 내용을 브라우저의 File API로만 읽는다. JSON의 이름·세부값은 HTML 삽입이 아닌 textContent를 사용한다. 파일 크기12MB, 사건 최대100,000개 유효성 검사, 화면 표시 최대5,000개 제한을 적용한다.

테스트: node --test tools/structural-timeline-viewer.test.cjs. 원본 SHA 고정 `four-game-runtime.yml` 워크플로의 Node 테스트에도 연결했다. 전체 CI 10/10 이후 병합.
