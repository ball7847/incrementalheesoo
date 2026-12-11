# CE 실제 Quantum 행동과 단독 초기화의 분리 (2026-12-11)

고정 공식 웹 배포 Calculator Evolution 1.1.37의 SHA-256 검증 원본을 VM에 적재해 `calcQuantumLabGain()`, `quantumReset()`, `quantum()`을 **주입된 조건부 Money·Research Point 상태에서 실제 실행**했다. [원본 실행 코드](../games/ce/quantum-native-reset-probe.cjs) · [재현 JSON](../games/ce/quantum-native-reset-samples.json).

| 조건 | 원본 호출 | 호출 전 Lab | 호출 후 Lab | Money/RP |
|---|---|---:|---:|---|
| Money1e100, RP9e10 (부족) | 호출 없음 | 0 | 0 | 보존 |
| Money1e100, RP1e11 | `quantumReset()`만 | 0 | **0** | 0/0 초기화 |
| 동일 조건 | `quantum()` | 0 | **1** | 0/0 초기화 |
| Money1e120, RP1e13, q36 보유 | `quantum()` | 0 | **3** | 0/0 초기화 |

업그레이드 36 보유 상태는 두 원본 행동 호출 이후에도 유지됐다. **보상 지급 `quantum()`과 단순 초기화 `quantumReset()`의 실질적 차이**를 확인했으므로, 새로운 게임의 프레스티지 시험에서도 초기화 함수만 직접 호출하고 보상을 검증했다고 주장해서는 안 된다.

재현: `python tools/fetch_evidence.py ce --directory ../work && node games/ce/quantum-native-reset-probe.cjs --check`.

원본 진행의 정상 Money/RP 수급, 해금 UI, 실제 최초 Quantum 플레이 소요 시간과 저장은 검증하지 않았다. 이는 초기 재화 **주입 상태**에서 원본 보상/리셋 함수를 통합한 제한된 M2/E3 정책 경로이며 브라우저 독립 참조가 아니다. M3·엄격 자동 밸런스 적격 0을 유지한다. 다음은 최초 Reboot→RP·Money 양쪽 수급→Quantum의 정상 원본 행동 시각을 추적하는 것이다.
