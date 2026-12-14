# TPT 50ms 경계: 원본 Vue UI와 부분 VM의 차이

이미 동결된 공식 GitHub 버전 `cec9198c8ce9a5c6d107179871cbe84fab92ae0d`의 세 독립 범위 자료를 **재계산만** 한다. 이 보고서는 새 Chromium 실행이 아니며, 기존 E4/M3 인증 구간 2개를 늘리지 않는다.

- [실제 Vue UI 첫 두 P 리셋](../games/tpt/tpt-native-ui-two-prestige-summary.json)
- [부분 원본 VM 3종 틱 길이](../games/tpt/first-p11-clock-sensitivity-samples.json)
- [공식 break_eternity Decimal 단독 누적 경계](../games/tpt/p11-decimal-grid-boundary-samples.json)

| 정책 | p11 구매 시각 | 기존 부분 원본 VM | 실제 원본 Vue UI | UI − 부분 VM |
|---|---:|---:|---:|---:|
| buy-now | 0 | 10.00초 | 10.05초 | +0.05초 |
| buy-at2 | 2 | 12.00초 | 12.05초 | +0.05초 |
| no-p11 | 미구매 | 미도달 | 25초 관측 종료 시 미도달 | 발생 시각 불명 |

공식 Decimal 연산만을 고립해 0.05초 간격으로 1 Point/s를 200회 더한 실험은 10초에 **10.000000000000007 Points**이며, 임계값 10을 넘는다. 따라서 **50ms 틱 Decimal 누적이 10.05초까지 부족해서 늦어진다는 단일 설명은 이 기존 자료로 성립하지 않는다.** 다른 0.1초 틱에선 100회 후 9.99999999999998 Points로 101번째 틱까지 부족한 현상이 존재하지만, 그것은 이번 50ms UI 경계와 다른 경우다.

원본 소스에서 확인된 호출 순서는 50ms `setInterval`의 `updateTemp() → gameLoop(diff) → fixNaNs()`이고, `gameLoop`는 `tmp.pointGen × diff`를 Points에 더한다. `js/technical/temp.js`는 `updateTemp()`에서 `getPointGen()`을 평가하며, `js/utils.js`의 `buyUpg`는 업그레이드 구매 직후 `updateTemp()`를 직접 호출하지 않는다. 이는 경계 원인을 추적할 단서이지 실제 UI가 한 틱 늦게 클릭 가능해지는 **원인을 독립 증명한 것은 아니다**.

## 재현

```sh
python growth-models/tpt_ui_vm_boundary_contrast.py --check
python -m unittest discover -s tests -p 'test_tpt_ui_vm_boundary_contrast.py' -v
```

또한 별도 [최소 신규 경제 모델](tpt-bounded-p11-model-comparison.md)은 정확한 Decimal 회계에서 10.00/12.00초에 리셋하므로, 실제 UI 10.05/12.05초보다 −0.05초 빠르다. **절대시간과 UI 클릭 시각의 차이를 결과에서 제거하지 않는다.** 추가 독립 원본 UI 경계 체크포인트와 상태 임시 캐시 확인이 없는 상태로 임의 +0.05초 보정값을 경제 수식에 넣는 것은 금지한다.

공식 고정 GitHub 코드와 공개 배포의 `index.html` SHA 불일치도 해결되지 않았다. 사람이 직접 플레이한 시간이나 모든 게임 계층의 동등성은 검증 범위가 아니다.
