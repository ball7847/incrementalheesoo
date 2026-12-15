# Calculator Evolution 원본 UI CPU/Base 상점 투자 순서 검증

공식 고정 소스 `5915cc2917923b8c7c5e646c5304a7ae9db3379f`의 HTML/JS 13파일 SHA-256을 확인한 새 Chromium 원본 게임 실행. 기존 [부분 원본 VM CPU/Base 5정책](../games/ce/cpu-base-purchase-order-samples.json)은 원본 `calcAll()`, `shopBuy()`를 호출하지만, 실험용 메모리/채굴 전환 스케줄러로 `game.programActive`를 직접 변경해 **실제 UI와의 동등성은 미검증** 상태였다.

이번 실험은 원본 HTML `goTab(0)/goTab(1)`, `activeProgram(0/1/2)`, `shopBuy(5)` CPU, `shopBuy(0)` Base를 각각 **실제 보이는 DOM 클릭**으로 수행한다. 33ms 원본 전체 게임 루프·가상 게임초를 사용하며 시작 재화/업그레이드를 주입하지 않는다.

| 정책 | 정해진 구매 우선순위 |
|---|---|
| cpu-first | CPU 1회 → Base 1회 |
| base-first | Base 1회 → CPU 1회 |
| cpu-only | CPU 1회 |
| base-only | Base 1회 |
| no-buy | 구매하지 않음 |

모든 정책은 Increment를 먼저 실행하며, Number가 현재 자리수 상한에 도달하면 Memory(자리수 증가 가능 시) 또는 Mine으로 바꾼다. Memory 1틱 이후 Increment로 돌아간다. 프로그램 교체 또한 원본 DOM 클릭으로 시행해 실제 원본의 프로세스 제한을 따른다. 구매 시각은 최초 구매 가능 시각과 실제 UI 구매 시각을 구분하고, 정책별 Money·Number·Base·Digits·CPU Hz·Money/s를 5게임초 내외로 수집한다. 결과는 240,000ms 미만의 마지막 33ms 틱(239,976ms)에 종료한다.

## 재현

[새 원본 브라우저 CI](../.github/workflows/ce-original-cpu-base-shop.yml)에서 다섯 개 독립 정책을 병렬로 실행한다.

```sh
node games/ce/original-cpu-base-shop-browser.cjs PINNED_CE_SOURCE_ROOT http://127.0.0.1:8770/ cpu-first
```

정식 결과는 각 정책 `ce-original-cpu-base-<policy>.json` 아티팩트와 CI 기록에서 확인한다. 현재는 **실험 코드 구현 및 실행/검증 의뢰** 단계이며 실측 구매시각을 임의로 예측하지 않는다. UI 전환과 VM 직접 상태변경의 차이가 발생하더라도 기존 동결 샘플을 수정하거나 모델을 해당 시간에 강제로 맞추지 않는다.

원본 정규화 게임 전체/사람의 실제 플레이 시간/게임 최적 플레이·Reboot/Quantum 루트는 이 범위 밖이다. **M2 한정 원본 실험**, 엄격 자동 밸런싱 적격0, 별도 E4/M3 2구간은 유지한다.
