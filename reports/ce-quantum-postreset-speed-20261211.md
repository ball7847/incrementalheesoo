# CE Quantum 실제 지급 Lab 수 → Qubit/s 성장률 (2026-12-11)

## 실험 경계 및 원본

[고정 원본 CE 1.1.37](https://spotky1004.com/Calculator-Evolution/)의 SHA-256 확인된 JS 원본을 VM에서 직접 호출했다. [실행 코드](../games/ce/quantum-postreset-speed-probe.cjs) · [실행 결과 동결 JSON](../games/ce/quantum-postreset-speed-samples.json).

첫 실험은 (A) `quantumReset()` 단독 원본 호출, (B) Money1e100/RP1e11에서 실제 `quantum()`, (C) Money1e120/RP1e13 및 Quantum36 보유 상태에서 실제 `quantum()` 호출 이후 `calcQubitSpeed()`를 계산한다. 실제 지급 전 Lab0, Qubit/s0이고, Money/RP/Quantum36는 조건부 주입 상태다.

다음으로 **Lab1/3 × Quantum36 미보유/보유의 2×2 교차 상태**를 별도 생성해, 같은 원본 `calcQubitSpeed()`로 독립적으로 효과를 분리했다. 교차 상태는 직접 보상을 받은 것이 아니라 **명시적 상태 주입한 함수 실행**으로 구분한다.

## 관측된 원본 생산량

| Lab 수 | Quantum36 없음 | Quantum36 보유 |
|---:|---:|---:|
| 1 | **7.2 Qubit/s** | **7.2 Qubit/s** |
| 3 | **19,363.21647384914 Qubit/s** | **19,363.21647384914 Qubit/s** |

- 실제 기본 `quantum()`: Lab 0→1 지급, Qubit/s 0→7.2.
- 실제 Quantum36 보유 `quantum()`: Lab 0→3 지급, Qubit/s 0→19,363.21647384914.
- 같은 Lab 수를 고정한 경우 Quantum36 보유 여부로 Qubit/s 변화가 관측되지 않았다(비율 **1**).
- Lab 3/1의 생산량 비율은 `19363.216473849139657 / 7.2 ≈ 2689.3356213679363`. 이 극단적 배율은 **검증된 원본 상태의 함수 결과**이지 정상 플레이에 걸리는 시간·최적 경제 구조를 나타내지 않는다.
- `quantumReset()`만 호출한 반례: Lab0, Qubit/s0. 지급 함수 `quantum()`과 초기화 함수를 혼동하면 첫 Quantum 보상의 효과를 누락한다.

## 설계 활용과 제약

이 한정된 실험에서 Quantum36이 높인 것은 **Lab 지급 수량(1→3)**이고, Lab 수가 Qubit 생산 수식의 비선형 배율을 바꿨다. 이를 새 게임에 자동 적용해야 한다는 뜻은 아니다. 그러나 환생 보상 개수의 변화가 단순 비례 생산 증가로만 이어진다고 가정하면 안 되며, 반드시 원본 효과 함수를 거쳐 후속 생산량을 검증해야 한다는 사례다.

여기서 계산한 Qubit/s는 조건부 상태의 원본 getter 결과이고 **생산액 1분 적립, 첫 Reboot부터의 정상 성장, 업적·추가 강화, 자동화, UI/저장, 브라우저 독립 대조**를 검증하지 않았다. 모델 수준 M2/E3; M3·엄격 자동 밸런스 준비는 여전히 0.

재현:
```sh
python tools/fetch_evidence.py ce --directory ../work
node games/ce/quantum-postreset-speed-probe.cjs --check
```

다음은 Qubit 적립·후속 Lab 구매·다음 Quantum 주기의 정상 원본 `calcAll()` 실행과 조건 해금/구매 가능 여부를 연결하고, 독립 브라우저 시간축을 대조할 것이다.
