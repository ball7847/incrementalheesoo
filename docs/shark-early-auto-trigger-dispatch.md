# Shark 원본 초기 자동화 3종의 실제 트리거 함수 호출 대상

고정 원본 `js/features/automation.js` SHA-256 검증 후 원본 VM에 등록된 `AUTOMATION[id].trigger()`를 **직접 호출**한다. 경제 상태를 변경하는 실제 구매 함수 본체만 추적용 대체 함수로 감싸 **호출 대상·전달 인자**를 기록한다.

- `shark`: `upgradeShark(true)` 호출. 일반적인 자동화 객체 구매가 아니라 Shark 수치 성장 함수의 자동실행.
- `su`: `buyAllSharkUpgrades(['s5','s4','s3','s2','s1'])` 호출. 원본 배열 순서 보존.
- `spu`: `buyAllSharkUpgrades(['p3','p2','p1'])` 호출. Shark prestige 계열 강화 3개를 대상으로 하는 함수.

위 3종은 **트리거 함수와 호출 대상만 원본 VM 실행으로 검증**했다. 구매 함수 자체는 대체하므로 실제 가격 소비·상한·실패·마일스톤·경제 연쇄 효과를 이 테스트만으로 검증했다고 주장하면 안 된다. 다른 20종은 서로 다른 보석/연구/광산/진화 등 고유 함수를 호출하므로 `purchase_action` 한 종류로 전부 변환할 수 없다. 실제 최초 발동 시각도 미확인이다.

실행: `python tools/fetch_evidence.py shark --directory ../work` 후 `node games/shark/early-automation-trigger-dispatch.cjs`. `source-and-runtime (shark)` GitHub Actions에 포함한다. 원본 전게임 패리티/엄격 자동 밸런스 적격 0을 유지한다.

후속: 초기 3종의 활성과 첫 실행 시계, 각 자동 구매 함수의 원본 실제 재화/레벨 전후 상태를 분리해 프로브하고, 그 후에만 source tagged action target으로 범용 엔진에 연결한다.
