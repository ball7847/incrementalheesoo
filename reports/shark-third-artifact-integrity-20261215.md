# Shark 세 번째 Prestige: 원본 JSON 바이트 재검증

## 목적

기존 원본 브라우저 [CI #49233745050](https://github.com/ball7847/incrementalheesoo/actions/runs/49233745050)은 두 정책을 독립 새 시작 원본 Chromium으로 실행했다. 이후 정책 요약 JSON에 원본 데이터 해시를 기록했으나, 분석 CLI는 외부에서 받은 JSON이 해당 **실제 원본 실행 파일인지 직접 확인하는 옵션이 없었다**.

이 기능은 두 파일의 **실제 SHA-256 바이트 해시를 동결된 원본 정책별 증거**와 대조해 맞지 않으면 중단한다. GitHub Actions 아티팩트가 원본 실행의 일부라는 명제는 별도 Actions 로그로 검증하며 SHA는 그 출처 파일의 바이트 동일성만 검증한다.

[전용 아티팩트 바이트 확인 Actions](../.github/workflows/shark-third-artifact-integrity.yml)은 실행 ID `49233745050`의 두 원본 JSON 아티팩트를 다운로드해 다음 명령을 수행한다.

```sh
python growth-models/shark_third_native_policy_analysis.py \
  --buy-p1 shark-third-prestige-buy-p1-result.json \
  --save-shard shark-third-prestige-save-shard-result.json \
  --verify-original-bytes --check \
  --output shark-third-source-verified-policy-comparison.json
```

동결 기준 파일 [원본 두 정책 요약](../growth-models/shark-third-native-two-policy-results-20261214.json)의 원본 SHA-256:

- `buy-p1` 파일: `c44c6e4f6b93b410b1c73b99d8c1a60d0418103edd3cb31fb84aa52f88badb1f`
- `save-shard` 파일: `235115b54def79a67df22a5986da895d160ac1ca06cc413f87d1be062d4cee65`

`--verify-original-bytes`를 지정하지 않은 합성 회귀 테스트 또는 임시 분석에서는 원본 파일 무결성 플래그 `source_original_json_bytes_verified=false`를 유지한다. 실제 원본 대조는 두 바이트 해시가 모두 맞아야 `true`가 된다. 다른 시각이나 조작된 게임 데이터가 원본이라는 주장으로 승격되는 것을 방지한다.

**제한:** 제시한 출처의 바이트를 보존했다는 의미이며 이 데이터가 6종 게임 전체, 타인 실제 플레이, 모든 정책의 최적성 또는 엄격 자동 밸런싱을 인증한다는 뜻이 아니다.
