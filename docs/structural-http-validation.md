# 로컬 성장구조 웹 UI HTTP 계약 검증

`python -m unittest discover -s tests -p test_structural_http.py -v`

127.0.0.1 임시 포트에서 실제 ThreadingHTTPServer를 실행하여 5개 합성 예제 다운로드, JS/CSS/HTML/CSP, 세 가지 POST 계산, Origin/Content-Type/요청 크기 제한, 잘못된 경로/JSON, 2개 동시 계산 제한을 검증한다. Python 순수 함수 결과만 확인하던 기존 테스트의 한계를 보완한다.

HTTP 시나리오는 최고 100000틱/100000회 평가로 강제한다. CLI는 기존 시뮬레이션 예산을 별도로 따른다. 브라우저 JS는 CI에서 node --check 검증. 이 결과는 헤드리스 브라우저 클릭 및 장기 원본 게임 UI 렌더링 검증이 아니라 **실제 HTTP 응답·정책 실행**의 통합 테스트다. 장기 계산의 CPU 시간/메모리 hard timeout은 별도 미구현이다.
