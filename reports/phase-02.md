# 2차 연구 묶음 결과와 검증 범위

프로젝트 전체 승인 이후 6종 인벤토리, 통합 색인, 대표 수식의 원본 비교, 초기 성장 모델, 비교 사례, 설계 가이드와 신규 밸런스 CLI를 실제 작성했다. 작업 상태는 **부분 완료**다. 전체 범위에 대한 완료 조건은 [ROADMAP.md](../ROADMAP.md), 계수는 [PROGRESS.md](../PROGRESS.md)에 기록한다.

## 확인한 결과

- CE의 Quantum 14는 UI의 Quantum Lab당 ×27과 CPU 계산 ×9가 다르다. Mine 업적의 보상 ID도 화면과 실제 계산이 다르다. 첫 RP 경계는 원본 엔진의 반올림에 민감했다.
- TPT 배포의 오프라인 설정은 남은 시간을 초 단위로 처리하면서 한도 비교에 3,600,000을 곱한다. 7,200초 입력이 3,600초로 제한되지 않고, 다음 틱에서 오프라인 720초와 온라인 0.05초가 함께 계산됐다.
- DD에서 66 Gold로 Miner를 개별 구매하면 3개, 일괄 구매하면 2개였다. DD 배포/소스의 Indigo Sigils 효과 차이도 해금 전과 후 실행으로 확인했다.
- IMR에서 정확히 10 Mass로 Muscler를 구매하면 레벨은 증가하고 Mass는 남았다. 요구 검사와 차감 조건의 비교 연산자가 다르다. Rage Power의 경계는 배포 Decimal 동작에서 이론 계산의 반올림과 차이가 있었다.
- Shark 24초 초기 모델에서 레벨만 산 정책은 보유량이 154.47 Fish, s1까지 산 정책은 108.87 Fish였다. 두 정책의 생산률은 각 24 Fish/s와 48 Fish/s였다.
- AD에서 초기 2티어의 수치와 우선순위 정책을 검증했다. 공급과 비용 승수를 각각 3점으로 잡아 초기 5분 경로의 민감도를 계산했다.

## 산출물 확인

| 상태 | 산출물 |
|---|---|
| 완료된 작업 단위 | 6종 공식 출처·기준 데이터, 통합 SQLite의 유효성·검색·관계, 이번 시험 범위의 데이터·수식 자동 검증, 개발·인수인계 문서, 신규 밸런스 CLI의 명시된 기능 |
| 부분 완료 | 콘텐츠 인벤토리, 재화·생산·업그레이드·프레스티지·해금·수식·제한 DB, 상호작용, 6종 시뮬레이터와 초기 성장 실험, 선택 민감도와 비교, 패턴과 AI 설계 가이드 |
| 미완료 | 코드와 UI·저장의 전수 모집단 확정, 후기·엔드게임·오프라인 전반 경로의 실행 재현, 모든 핵심 변수와 플레이 정책의 결합 시험, 전체 20개 최종 산출물의 완료 감사 |

## 검증 명령

- `python -m unittest discover -s tests -v`
- `python tools/fetch_evidence.py all --directory ../work`
- `node --test games/ce/runtime.test.cjs`
- `node --expose-internals games/tpt/test.cjs` 및 `node --expose-internals games/dd/test.cjs`
- `node games/imr/analyze.cjs` 및 `node games/shark/analyze.cjs`
- AD는 [고정 소스 재현](../games/ad/README.md)의 inventory, verify, model 3종 명령 사용
- `python database/query.py build /tmp/incremental.sqlite` 및 `python database/query.py --index /tmp/incremental.sqlite audit`

추가로 Classic 1.2를 별도 버전으로 색인했다. 초기 6종 실험과 Classic 보조 실험의 원본·식별자·버전은 구분되어 있다. 6종 초기 구간에 대한 비용 또는 생산 민감도 자료는 [비교 분석](../comparisons/README.md)에 있다.
