# TPT 원본 Vue UI 0~25게임초 Points 생산 곡선 대조

## 검증 목표

이 실험은 한정된 P→p11→두 번째 P 이벤트 시각만 맞추는 것에서 더 나아가, 공식 GitHub 고정 원본 `cec9198c8ce9a5c6d107179871cbe84fab92ae0d`의 **실제 Vue UI 정책을 새 Chromium에서 다시 실행**해 여러 시각의 Points 잔액, P 포인트, 실제 생산율과 p11 상태를 설계 엔진과 비교한다.

- `buy-now`: p11 즉시 구매, 두 번째 P 실제 UI 리셋 10.05게임초.
- `buy-at2`: p11은 2.00게임초에만 구매하고 환생 가능 여부는 매 0.05초 점검, 두 번째 P 실제 UI 리셋 12.05게임초.
- `no-p11`: 두 번째 P는 25게임초 내 미관측. 미관측 시간을 사건 시각으로 치환하지 않는다.
- 공통 시작: 원본 Fresh Points10→첫 P UI Prestige 0초→p11 분기. 정책마다 별도의 원본 페이지를 사용한다.
- 출처 한계: 브라우저는 **고정 공식 GitHub 원본**에 기반한다. 공개 배포 `index.html` SHA 불일치는 기존과 동일. **가상 50ms 게임초**이며 사람이 플레이한 벽시계 시간은 아니다.

## 재현

원본 재실행 CI: [워크플로](../.github/workflows/tpt-original-point-curve.yml). 원본 실행 아티팩트 `tpt-original-point-curve.json`와 별도 모델 비교 결과 `tpt-original-point-curve-comparison.json`를 함께 업로드한다.

```sh
node games/tpt/tpt-original-ui-point-curve.cjs PINNED_ORIGINAL_ROOT http://127.0.0.1:8766/
python growth-models/tpt_native_point_curve_compare.py --trace tpt-original-point-curve.json --output tpt-original-point-curve-comparison.json --check
```

실제 공개 Playwright 원본 코드와 Vue 2.6.12, Chromium 설치 및 HTTP 서버는 CI 워크플로를 따른다. 원본 시각 기준 0.05·0.1·0.25초 및 0.5~25초의 선택된 체크포인트, 9.95/10/10.05초와 11.95/12/12.05초 경계를 포함한다. 각 정책에서 두 번째 P UI 리셋 이후 자료를 **측정하지 않는다**. 이벤트 직전 상태와 이벤트 직후 상태를 한 시각으로 섞지 않으며, 리셋 시각의 행은 실제 UI 클릭 후 상태를 기록한다.

모델 비교는 `balance/examples/tpt-p11-source-cache-{buy-now,buy-at2,no-p11}.json`을 사용한다. 허용 절대 오차는 Points/Points 초당 생산율 각각 **1×10^-10**으로 지정한다. 실제 첫/두 번째 P 이벤트, 재화 P 포인트, p11 보유도 동시에 대조하며 하나라도 틀리면 CI 실패로 처리한다. 모든 결과는 새 원본 실행 후 확정해야 하며, 이 파일의 생성만으로 검증 성공을 주장하지 않는다.

## 제한

**원본 첫 P/p11/P 구간의 시간별 경로 일치**가 성공하더라도 다른 레이어, 장기 환생, 저장/오프라인, 실제 입력 지연, 게임 전반의 최적성 또는 E4/M3 추가 인증을 뜻하지 않는다. 모델의 선언된 정책·초기상태와 원본 UI를 독립적으로 다시 실행해야 하고 외부 원본 동결 바이트 인증을 생략할 수 없다. 엄격 자동 밸런싱 적격은 여전히 0이다.
