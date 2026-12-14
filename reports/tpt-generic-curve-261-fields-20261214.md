# 원본 TPT 87개 성장 곡선 체크포인트의 범용 도구 재검증

## 실제 신규 CI 교차 검증 결과

[원본 Chromium + 기존 전용 비교 + 범용 숫자 비교 CI #49232464347](https://github.com/ball7847/incrementalheesoo/actions/runs/49232464347)에서 다음을 기록했다.

- 공식 TPT 1.3.1 동일 핀 원본 Vue **87 체크포인트·261 수치 비교 통과**, SHA 검증 `true`.
- 최대 Points 절대 오차: 즉시 p11 및 2초 지연 정책 각각 `2e-14`, p11 미구매 `0`. 초당 생산율·P 포인트 잔액 차이 `0`.
- 완전히 별도 실행된 [앞선 TPT CI #49229889906](https://github.com/ball7847/incrementalheesoo/actions/runs/49229889906)의 원본 `tpt-original-point-curve.json` **25,392바이트와 SHA-256 `3940826da70f8a1994152ae4d122c800c8a1c257616c2be274a543810cb7ac89`가 이번 재실행과 정확히 같았다**. 파생 전용 비교 JSON 역시 SHA-256 `a15523aee7453a7adbcb09155b6ab75b9fdd7d966eeae87626225f928bd728b4`로 일치했다.
- 이번 범용 비교 결과: SHA-256 `cb1dc9d478d38c1c8bf8c2133e17221aee5c2ff4788c19811c1fc5790a7bcee1`. [3종 원본/모델/범용 대조 아티팩트 #16726195470](https://github.com/ball7847/incrementalheesoo/actions/runs/49232464347/artifacts/16726195470).

**두 번의 고정 원본 브라우저 실행에서 원본 체크포인트 파일 바이트와 전용 대조 결과까지 일치한 것**이며, 이 출처 검증이 전체 게임 플레이를 증명하거나 사람 플레이 데이터를 만든 것은 아니다.


2026-12-14의 [직접 Chromium/Vue 원본 87개 체크포인트](../reports/tpt-original-point-curve-20261214.md)를 전용 TPT 스크립트뿐 아니라 신규 `balance compare-curve`의 **공통 데이터 계약**으로 옮겨 별도 검증한다.

```sh
python growth-models/tpt_original_to_generic_curve.py --trace tpt-original-point-curve.json --output tpt-original-generic-curve-comparison.json --check
```

동결 공식 SHA `cec9198c8ce9a5c6d107179871cbe84fab92ae0d`, 원본 P UI 환생과 p11 구매 시각을 확인하고, 정책별 22·29·36개 체크포인트를 실제 모델 시뮬레이션 틱에 일치시킨다. 숫자 항목은 시점당 **Points 잔액·P 포인트 잔액·Points/s 생산율의 3개**, 총 **87×3=261개**다.

원본 새 브라우저 재생 중 생성된 `tpt-original-point-curve.json`의 SHA-256을 재계산하고, 참조 파일의 원본 메타데이터와 동일해야 한다. 관측 시간은 가상 50ms 게임초이고 모델의 `post_actions_pre_production` 체크포인트와 매칭한다. Points 잔액 허용 절대 오차는 `1e-10`, P 포인트·생산율은 `0`이다.

새 [TPT 원본 생산 곡선 CI](../.github/workflows/tpt-original-point-curve.yml)는 원본과 모델의 전용 비교를 계속 수행하며, 그 **같은 원본 실행 자료**에 범용 도구 검증을 추가한다. 결과 `tpt-original-generic-curve-comparison.json`은 GitHub Actions 아티팩트로 보존한다.

일치로 증명되는 것은 **이 3개 정책과 초기 P/p11 구간의 측정 시각별 수치**뿐이다. 전체 TPT나 다른 5게임, 장기 성장, 오프라인, 실제 벽시계 플레이, 전체 M3 인증을 주장하지 않는다. 사용자의 새 게임에 수치를 자동 확정하지 않으며 `automatic_balance_ready=false`를 계속 유지한다.
