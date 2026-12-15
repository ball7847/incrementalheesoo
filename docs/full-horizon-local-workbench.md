# 로컬 전체기간 고정 틱/가속 동등성

로컬 웹 서버 `python -m balance.structural_web_app --port 8766`에서 전체기간 비교 모드를 선택한다. UI는 최대 20,000 고정 틱으로 제한하며 더 긴 내부 합성 게임시간은 CLI(`python -m balance.full_horizon_parity_audit balance/examples/full-horizon-weeklong-parity.json`)에서 최대 100,000 평가까지 검증한다.

UI 예제는 8,000 게임초, 10초 격자의 주입된 합성 경제 정책으로 반복 환생 3회, 마일스톤·레이어·자동화 진행을 다룬다. 출력은 이벤트·상태·재화 회계·자동화·환생 감사의 정확한 일치 여부다. 인간 현실 경과시간이나 원본 게임의 인증이 아니다.
