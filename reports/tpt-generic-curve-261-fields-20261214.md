# 원본 TPT 87개 성장 곡선 체크포인트의 범용 도구 재검증

2026-12-14의 [직접 Chromium/Vue 원본 87개 체크포인트](../reports/tpt-original-point-curve-20261214.md)를 전용 TPT 스크립트뿐 아니라 신규 `balance compare-curve`의 **공통 데이터 계약**으로 옮겨 별도 검증한다.

```sh
python growth-models/tpt_original_to_generic_curve.py --trace tpt-original-point-curve.json --output tpt-original-generic-curve-comparison.json --check
```

동결 공식 SHA `cec9198c8ce9a5c6d107179871cbe84fab92ae0d`, 원본 P UI 환생과 p11 구매 시각을 확인하고, 정책별 22·29·36개 체크포인트를 실제 모델 시뮬레이션 틱에 일치시킨다. 숫자 항목은 시점당 **Points 잔액·P 포인트 잔액·Points/s 생산율의 3개**, 총 **87×3=261개**다.

원본 새 브라우저 재생 중 생성된 `tpt-original-point-curve.json`의 SHA-256을 재계산하고, 참조 파일의 원본 메타데이터와 동일해야 한다. 관측 시간은 가상 50ms 게임초이고 모델의 `post_actions_pre_production` 체크포인트와 매칭한다. Points 잔액 허용 절대 오차는 `1e-10`, P 포인트·생산율은 `0`이다.

새 [TPT 원본 생산 곡선 CI](../.github/workflows/tpt-original-point-curve.yml)는 원본과 모델의 전용 비교를 계속 수행하며, 그 **같은 원본 실행 자료**에 범용 도구 검증을 추가한다. 결과 `tpt-original-generic-curve-comparison.json`은 GitHub Actions 아티팩트로 보존한다.

일치로 증명되는 것은 **이 3개 정책과 초기 P/p11 구간의 측정 시각별 수치**뿐이다. 전체 TPT나 다른 5게임, 장기 성장, 오프라인, 실제 벽시계 플레이, 전체 M3 인증을 주장하지 않는다. 사용자의 새 게임에 수치를 자동 확정하지 않으며 `automatic_balance_ready=false`를 계속 유지한다.
