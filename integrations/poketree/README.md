# PokeTree Incremental → 별도 밸런싱 연구 도구

> **2026-12-17 다음 대화 재개:** [포켓몬 성장 효과 기획 + 40회 실제 시뮬레이션 진단 + 구매 전략 개선 과제](pokemon-effects-next-session.md). 포켓몬 고유 효과는 사용자 승인/게임 구현 전의 **기획 후보**입니다. 시뮬레이터 코드에 자동 적용하지 마세요.

## 목적 및 분리 원칙

- 이 모듈은 **`ball7847/incrementalheesoo`** 안에서만 실행한다. 게임 저장소 `ball7847/poketreeincremental`의 `web-game`, `dist`, GitHub Pages 배포 설정 및 다운로드 크기에는 **어떠한 변경도 없다**.
- `reference.json`은 PokeTree 커밋 **`9dd249f0e7a44ef813dc19e5d339bc42bf8bc0ff`**의 경제 공식/14종 조건을 참조한 **선택된 설정 데이터 스냅샷**이다. 원본 JS 소스를 그대로 저장하지 않는다.
- 모든 시간은 **게임 시뮬레이션 초**이다. 현실 28일·플레이어 실제 수동 구매 전략·오프라인 생산으로 추정하지 않는다.
- TL10의 예전 300초 목표는 **폐기**되었으므로 다시 강제하거나 자동 목표로 사용하지 않는다.
- 비용 1.5배, 대상 레벨20의 추가 타입에너지10은 **임시 게임 수치**일 뿐 확정 가격이 아니다. TL/LL/RL 목표20부터 각각 노말/풀/땅을 소비하는 규칙만 확정.

## 실행

```sh
python -m unittest tests.test_poketree_integration -v
python -m integrations.poketree --horizon 1800 --step 1 --policy gate-aware --seed 42 --output /tmp/poketree-gate-aware.json
python -m integrations.poketree --portfolio --horizon 1800 --trials 4 --output /tmp/poketree-portfolio.json
```

위 예제는 테스트나 데이터 분석을 실행하는 방법이며 게임에 자동 구매를 넣지 않는다. 게임에서는 UI를 누를 때만 구매하지만, 연구용 정책은 `purchase_every` 간격에 최대 한 건을 **가상 자동 구매**한다.

## 지원 및 미지원

| 항목 | 지원 여부 |
|---|---|
| TL·LL·RL 비용 및 GP 공식, LL 내부 보너스 합연산, 영향력 | 초기 게임 구간 수치 구현 |
| 14종 해금 TL/LL/RL/누적GP/영향력/AND/OR 및 종 5마리 체인 | 지원 |
| 종별 가중치 추첨(0→1,1→2,2→5,이후 5+floor√(n−2)), 60초~10km1초 지수간격 | 지원 |
| 포켓몬 유형당 타입에너지 기본1/초, 복합타입 각1/초 | 지원 |
| GP+노말/풀/땅 에너지 복합 강화 및 소비 원장 | 지원 |
| 정책별 게임시간 변화, 최초 해금·첫 포획, 최초 레벨20 구매·재화 지출 | 지원 |
| 고정 난수 시드 재현, 정책·시드 포트폴리오 비교, 미관측 우측 검열 | 지원 |
| 원본 JS와의 자동 실시간 비교·원본 전체 동등성 | **미지원**. 별도 정밀 대조 필요 |
| region, 버프, 환생/리셋, 자동화/오프라인, 현실시간 | **미지원** |
| 큰 수 계층(exponent towers), break_eternity.js 연산 동일성 | **미지원**. Python Decimal 근사 |
| 모든 플레이 정책의 전역 최적성 및 전체 게임 밸런스 | **검증되지 않음** |

## 게임 측 코드 및 동기화

출처 명시: [게임 공식](https://github.com/ball7847/poketreeincremental/blob/9dd249f0e7a44ef813dc19e5d339bc42bf8bc0ff/web-game/src/balance-model.js), [코스트/기준](https://github.com/ball7847/poketreeincremental/blob/9dd249f0e7a44ef813dc19e5d339bc42bf8bc0ff/web-game/src/balance-config.js), [14종 데이터](https://github.com/ball7847/poketreeincremental/blob/9dd249f0e7a44ef813dc19e5d339bc42bf8bc0ff/web-game/src/pokemon.js), [틱/구매](https://github.com/ball7847/poketreeincremental/blob/9dd249f0e7a44ef813dc19e5d339bc42bf8bc0ff/web-game/src/game.js).

게임 `main`의 SHA가 바뀌면 항상 소스 변경을 비교하고 스냅샷/테스트를 동기화해야 한다. **시뮬레이션은 소스 연동이 아닌 고정 스냅샷 실행**이며 변경사항의 자동 실시간 반영을 주장하지 않는다.

### 정확성/시간 해석

실게임 `tick`의 순서: 이전 포켓몬 생산→GP·에너지 누적→유입 후보 판정/추첨. 연구 정책은 **틱 종료 후** 구매를 수행한다. 포획 직후 포켓몬은 **다음 틱부터 에너지 생산**한다. 후보가 0종일 때 유입 시간은 전혀 증가하지 않는다.

고정 스텝 `step <= 1`이며 tick 타이밍과 구매 결정이 더 작은 간격일 경우 결과가 달라질 수 있다. `state.arrivalElapsed` 초는 영향력이 바뀔 때 초기화하지 않는다. 고속 대량 유입·정밀 초대형 재화·게임 실행 브라우저 패리티를 입증하지 않았다.

### 주요 출력

`milestones.first_unlock`과 `milestones.first_capture`를 분리하고, `first_gate_purchase`, `first_level`, `accounting.spent_gp`, `accounting.spent_energy`, `no_species_seconds`, `samples`를 기록한다. 씨앗별 수집 확률 분석은 통계 요약에서 관측 건수를 표시하며 **미획득을 평균 획득시간으로 보정하지 않는다**.

향후 개발: 실제 JS 엔진과 주요 경계 스텝 교차 검증 → 규칙 변경 자동 스냅샷 무결성 검사 → 대량 시드 난수 분포 → 통합 ROI·행동 정책 → 범용 엔진의 원장·자동화·환생 연결.

## 분석 보고서 및 원본 엔진 대조 CI
```sh
python -m integrations.poketree.diagnose --horizon 1800 --trials 8 --out /tmp/poketree-research
```
해당 실행은 정책별 8개 독립 난수 시드(총 24회)를 돌려 `cohort.json`, `diagnostics.json`, `diagnostics.md`를 생성한다. 별도 [PokeTree source-pinned cross-engine parity](../../.github/workflows/poketree-cross-engine.yml) GitHub Actions 워크플로는 실제 JS 소스를 임시 디렉터리에 체크아웃해 Python 모델과 공식·비용·조건/대표 상태전이 **240개 대조 항목**을 확인하고 보고서를 Actions artifact로 제공한다. 미래 PokeTree 커밋으로 자동 갱신되거나 원본 전체 게임 패리티를 증명하는 것은 아니다.

## 원본 전체 틱 일부 교차검증
원본 JS는 1초 단위 600틱 동안 idle/tree-first/balanced 세 가지 정책을 직접 실행한다. 각 정책의 **6개 대표 시점**에서 레벨·개체 수·잔액·생산 누적·영향력·3종 에너지 등을 Python 시뮬레이터에 대조한다. 난수는 모든 유입에서 0.25로 고정해 다른 언어의 난수 생성기 차이를 제거한다. 이 대조는 초기 600초 구간에만 해당하며 1초 틱보다 짧은 모바일 프레임·다른 난수·후반 대형 수 연산까지 입증하지 않는다.

## 자동 동기화 (2026-12-16 구현)

- 워크플로: [PokeTree automatic source rule synchronization](../../.github/workflows/poketree-auto-sync.yml).
- 기본 주기: **6시간 간격 UTC cron** (`17 */6 * * *`). GitHub Actions의 실제 시작 시간은 지연될 수 있다.
- 추가 실행: GitHub Actions 화면의 `workflow_dispatch`를 통한 수동 실행.
- 연구 저장소의 extractor/sync 스크립트 변경에도 CI 검증을 수행한다. **게임 변경이 연구 저장소에 즉시 웹훅을 보내는 방식은 아니다.**
- 단계: 현재 PokeTree `main` 읽기 전용 체크아웃 → Node22로 실제 `BALANCE`·`SPECIES` 추출 → JS 경제 핵심 파일의 알고리즘 핑거프린트 검사 → 지원 규칙 스키마 검증 → 기존 snapshot과 **source.commit을 제외한 내용** 비교.
- 게임 UI만 바뀌거나 모델링 데이터가 같으면 **PR 없이 종료**한다. 이때 이전 스냅샷의 검증 커밋은 그대로 유지한다.
- 규칙 데이터가 바뀌면 새 후보를 임시 디렉터리에 생성하고 `POKETREE_REFERENCE` 환경변수로 **아직 커밋하지 않은 후보**를 Python 모델에 로드한다.
- 새 규칙에 대해 원본 JS↔Python 비용/해금/600초 3정책 상태 대조 및 PokeTree 테스트 실행. 통과한 규칙 파일만 별도 artifact로 다음 Job에 전달한다.
- 최종 job이 `peter-evans/create-pull-request@v7`로 **`automation/poketree-rule-sync` PR을 생성/갱신**한다. GitHub 저장소 설정에서 Actions의 PR 생성이 허용되고 token 권한이 있어야 동작한다. **자동 병합·게임 규칙 수정은 하지 않는다.**
- 출처 코드의 공식·구매·틱·추첨 알고리즘 또는 수치 엔진이 바뀌면 **동기화 실패(수동 모델 개발 필요)**. 현재 지원하지 않는 `region` 등 신규 조건·중첩 규칙도 거부한다.
- 분석 코드는 계속 `incrementalheesoo`에서만 실행하고 PokeTree 게임 번들/저장 파일은 변경하지 않는다. 현재 미구현인 지역 해금 임계값·면적 기반 수용량·예시 타입 버프도 데이터만 자동 반영하지 않고 변경 시 수동 분석 대상으로 차단한다.

### 중요 보장 범위
현재 extractor는 게임 내 `balance-config.js` 및 `pokemon.js`의 지원되는 데이터 선언을 대상으로 한다. `balance-model.js`, `game.js`, 포켓몬 추첨 로직, `large-number.js`, `package.json`이 달라지면 검증 불가능한 변형으로 **차단**한다. 해당 방식은 누락 없는 모든 소스 변경 감지나 전 게임 완전한 동등성 인증을 뜻하지 않는다. 게임 화면의 프레임 스케줄러 `main.js`에서는 틱/저장 프레임 코드 구간을 별도 핑거프린트로 검사한다. 해당 구간 변경은 자동 동기화를 차단하며 **별도 브라우저 플레이 검증**이 필요하다. 일반적인 UI 표시 코드 변경은 규칙 변경으로 간주하지 않는다.

### 검증
별도 `poketree-cross-engine.yml`은 실제 게임 원본 데이터와 추출 파일 일치, **가상 꼬렛 등장 조건 변경을 실제 JS/연구 모델 양쪽에 적용한 교차 테스트**, 포켓몬 계산 알고리즘 변경 시 동기화가 중단되는지 확인한다. `sync-status.py` 회귀 테스트로 UI/커밋만 변경된 경우와 실제 규칙 변경을 구별한다.

### 운영 주의
- 게임 코드를 바꿨지만 연구 저장소에 PR이 없다면 **변경이 없어서인지, 검증 실패인지** Actions 실행 기록을 확인한다.
- GitHub Actions `GITHUB_TOKEN`에 PR 생성 권한이 허용되지 않았다면 `propose` job이 실패할 수 있다. 이 경우 검증된 JSON artifact를 이용해 수동 PR을 생성하거나 GitHub 저장소의 Actions 권한 설정을 조정한다.
- 실패한 최신 규칙을 이전 성공 스냅샷으로 몰래 대체하거나, 승인되지 않은 새로운 경제 공식을 자동 채택하지 않는다.
