# Shark Incremental

## 원본 첫 Prestige 이후 Shark 자동화 네 단계 경계 (2026-12-16)

[원본 주입 상태 실제 함수 검증](../../docs/shark-original-first-automation-gates.md) · `node games/shark/original-first-automation-stage-gates.cjs`. 첫 Prestige DOM 동결 상태 feature1/Shards1은 첫 Shark 자동화가 잠겨 있다. feature2+1000 shards를 별도 **주입**하면 원본 구매→활성화→1초 스케줄러 조각→실제 Shark 레벨 구매 경계를 검사한다. 인간 실제 첫 자동화 실행 시간은 미확인. CI 성공과 PR 병합 전까지 완료로 판정하지 않는다.


## 2026-12-11 PR #51 원본 검증·첫 Prestige 회복

- [실제 실행 결과 및 재개 명령](../../reports/shark-prestige-native-recovery-20261211.md). 기존 CI 실패를 재현하고 s1→s3 캐시 지연, 긴 dt의 Decimal 구매 경계 불일치를 수정했다. 모든 calc(0.1)을 유지하고 고정 캐시만 생략한다.
- 원본 첫 Prestige: 상한600 **3052.4초**, 상한400 **3839.3초**, 상한300 후 재투자 **5122.2초**; 상한300은 7200초 미도달. 기존 산술 예측의 3052.2/3839/5121.9는 캐시 수정 전 이력이다.
- 실제 리셋 보상1, Fish/레벨/s1~s4 초기화, p1 비용1·생산효과3. 다음 Prestige는 첫 Shard 저축 **3052.4초**, p1 투자 **1238.3초**. 회복 기준별 시간은 보고서/JSON에 분리했다.
- 원본 관측은 `prestige-native-sparse-samples.json`, 회복은 `prestige-recovery-samples.json`, 축소 모델은 별도 유지. Python84 통과. 전용 CI는 네 정책을 매 틱 전체 원본 참조와 대조하며 전체 CI 성공 후 병합한다.
- M2/E3 범위. 원본 기존14구간/72정책/34쌍·정규화2551·수식47·M3=0·자동밸런스 적격0 유지; 신규 별도 실험을 합산하지 않았다.
- 다음: 정상30FPS/같은 행동예산 참조 및 TPT P→p11→둘째 P 독립 원본 확인. 반복 Prestige의 목표보상/시간주기 최적화와 Core는 미완료.


## 첫 Prestige 목표 산술 모델 (2026-12-11)
[보고서](../../reports/shark-prestige-projection-20261211.md) · [87개 예측](prestige-projection-samples.json) · `node games/shark/prestige-projection.cjs --check`. 기존 원본 92개 관측점과 대조 후 320초 일부 관측 상태에서 연장한 모델. 새 원본 실측이 아니며 M2/자동밸런스 false. 희소 원본 VM 리셋·p1 검증용 `node games/shark/prestige-native-sparse-probe.cjs`는 CI 결과를 확인해야 한다.


## 첫 Lv.7·s2 구매 연속 원본 실험 (2026-12-11)

[320초 10Hz s1 저축 전환 3정책](../../reports/shark-first-s2-reserve-320s-20261211.md) · [240초 같은 시계 기준선](../../reports/shark-first-s2-investment-240s-20261211.md) · [99체크포인트](first-s2-reserve-320s-10hz-samples.json). s1을 120초부터 저축하면 첫 s2 구매 188.2초, 240초부터 저축하면 284.2초, 계속 사면 320초 미도달. 공식 원본 구매 함수를 사용했으나 실험 시계 **10Hz**는 원본 브라우저의 30FPS가 아니며, 120초 Fish 잔액의 두 시계 차이 약 54.84%가 확인되었다. 정상 플레이 도달시간·M3·자동 밸런스 인증이 아닌 E2/M2 부분 성장 정책 결과.


## Shark 120초 원본 투자·Prestige 도달성 실험 (2026-12-11)

[연속 원본 실행 보고서](../../reports/shark-prestige-continuation-120s-20261211.md) · [고정 JSON](prestige-continuation-120s-samples.json) · `node games/shark/prestige-continuation-120s-probe.cjs --check`. 30fps 원본 VM 120초, 기존 42초 검증 결과 유지. Lv.5는 s1 반복 구매 두 정책에서 93.4667초, 레벨만/1회 구매에서는 미도달. 반복 정책 s1 61회, 종료 Fish/s 9,920. 최초 Prestige 조건 누적 Fish 1e36은 네 정책 모두 미도달, 리셋 0회. 240초 시험의 Node VM 제한 210초 초과를 인게임 정체로 해석하지 않음. 정상 플레이·브라우저 시계·오프라인·자동화·Core는 미검증(E2/M2).


분석 기준은 기존 배포 대조에서 확인한 `7c4003568bc62e070cb35e612674efce9ee2ef90`다. 저장 형식 번호는 3이다. 공개 HTML의 동일 사이트 JavaScript를 고정 SHA-256과 대조한 뒤 Node VM에 HTML 순서대로 로드했다. 게임 초기화에서 재화 등록과 영문 언어 데이터 초기화를 실행하며, UI 호출과 타이머 등록을 스텁으로 연결한다. [공식 배포](https://mrredshark77.github.io/shark-incremental/) · [고정 소스](https://github.com/MrRedShark77/shark-incremental/tree/7c4003568bc62e070cb35e612674efce9ee2ef90)

## 조사 자료

- `inventory.json`은 1차 정적 목록에 더해 배포 코드가 동적으로 등록한 Exploration, 광석, Constellation, Galactic Exploration 재화를 포함한다. 재화 등록과 레벨 성장 부류에서 후보가 중복될 수 있고 일부 개체 목록은 함수 안에서 조건부로 만들어지므로 이 수치는 전체 콘텐츠 분모로 사용할 수 없다.
- `records.json`은 Shark 레벨 및 s1 구매 비용과 역산, 초기 Fish 생산, 첫 Prestige 보상과 리셋, 소프트캡, overflow, 스케일과 역스케일 실행 대조를 담는다.
- `simulation.json`은 초기 저장에서 원본 `updateTemp`, `calc`, 구매 처리 함수를 30Hz 고정 틱에 사용한 초기 24초 궤적이다. 입력 정책은 방치, 레벨만 구매, 레벨과 s1 구매이며 UI 반응시간이나 오프라인 진행은 포함하지 않았다.

## 시스템 관계와 수치 특징

- 첫 Shark 레벨 비용은 Fish 1이다. 일반 상태 초기 레벨 비용은 `10^l`에서 시작하지만 레벨 10부터 첫 스케일이 적용된다. 스케일이 적용되는 레벨 20 비용은 `1e40`이며 역산 함수의 대상 레벨은 21이다. [Shark 레벨 구매](https://mrredshark77.github.io/shark-incremental/js/features/shark.js) · [스케일 규칙](https://mrredshark77.github.io/shark-incremental/js/modules/scalings.js)
- Shark 레벨에 따라 Fish 생산 기반이 올라가고, s1은 초기 Fish 생산의 곱셈 항이다. 후반에는 곱셈 묶음 뒤 제곱·루트·expPow·overflow를 거쳐 slog10 공간에서 추가 수정 후 테트레이션한다. DNA 마일스톤 획득 여부에 따라 생산 하드캡과 slog 소프트캡의 동작이 바뀐다. [Fish 생산](https://mrredshark77.github.io/shark-incremental/js/modules/currency.js)
- 첫 Prestige의 조건은 누적 Fish `1e36`이다. 기본 입력에서 보상은 1이며 누적 Fish `1e40`에서는 17이다. 보상을 크레딧으로 반영한 뒤 Fish는 1, 누적 Fish와 Shark 레벨은 0으로 돌아가고 Fish 업그레이드 s1~s4가 초기화된다. Core 리셋은 Prestige 및 탐험 상태 일부를 초기화한 뒤 Prestige 초기화를 연쇄 호출한다. [프레스티지 지급 및 초기화](https://mrredshark77.github.io/shark-incremental/js/features/resets.js)
- 일반 자동화의 틱 간격 하한은 `1/FPS`다. 원본 `calc`는 누적 경과 시간이 임계에 도달하면 한 차례만 실행하고 나머지 시간을 저장한다. 오프라인 모드는 `max(12,time/5)` 속도로 여러 압축 틱을 실행한다. 오프라인 전략에는 자동화 횟수를 그대로 선형 확대할 수 없다. [자동화 처리](https://mrredshark77.github.io/shark-incremental/js/calc.js) · [오프라인 루프](https://mrredshark77.github.io/shark-incremental/js/features/offline.js)

- 24초 후 레벨만 구매한 정책은 약 154.47 Fish를 보유하고 초당 24 Fish를 생산한다. s1도 구매한 정책은 약 108.87 Fish를 보유하고 초당 48 Fish를 생산한다. 두 정책에서 세 번째 레벨을 17.57초에 구매했고, s1 구매 시점은 21.73초다. 단기 보유량과 다음 구간 생산량을 별도로 비교한 결과다.

## 검증 및 미해결 범위

저장소 루트에서 `node games/shark/analyze.cjs`를 실행해 스냅샷, 대조 수식, 궤적을 다시 확인할 수 있다. `--write`는 관측 기준에 맞는 JSON을 다시 생성한다. 기본 캐시는 인접한 `../work`다. 캐시가 없으면 `python tools/fetch_evidence.py shark`로 기준 해시와 일치하는 배포 파일을 다시 확보할 수 있다.

후반부 레지스트리의 인게임 노출, 업그레이드·연구의 모든 효과식 및 해금 분기, 동적 초기화와 보존 조건, 오프라인 시뮬레이션, 장기 궤적·민감도는 후속 검토 대상이다.

## 리셋 연쇄와 자동화 구매의 실행 검사

- [조건부 원본 실험](../../reports/shark-conditional-reset-automation-20261210.md) · `node games/shark/conditional-reset-regression.cjs` · `node games/shark/automation-purchase-regression.cjs`.
- 핵심: Humanoid 목표 3 복원 후 Core 호출이 0~3 탐험 깊이를 다시 0으로 만든다(c2=0 조건). 자동화 구매 역시 목표 단위 가격 차감을 수행한다. 개별 조건별 VM 테스트이며 실제 장기 플레이 재현과 구별한다.

- AUTOMATION 23종 전체의 초기 비용·상한·최소 실행 간격은 [표본 JSON](automation-interval-samples.json)과 `node games/shark/automation-interval-probe.cjs --check`로 고정했다. 해금 후 실제 구매/트리거 전수 검증이 아님.

## Prestige / Core 보상 원본 표본

- [58개 누적 재화·보상 경계 실험](../../reports/shark-prestige-core-gain-20261210.md) · [원본 실행 고정 데이터](prestige-core-gain-samples.json) · `node games/shark/prestige-core-gain-probe.cjs --check`.
- 특정 시간의 성장량이 아닌 초기화한 상태에 누적 재화·연구/레벨을 주입해 얻은 보상 함수의 표본이다.

## 원본 VM 42초 s1 투자 정책의 Fish 잔고 역전 (2026-12-11)

[레벨만 구매 / s1 매번 구매 / s1 최초 1회 구매 비교](../../reports/shark-s1-investment-42s-20261211.md) · [실행·명령·초 단위 체크포인트](early-s1-extended-samples.json) · `node games/shark/early-s1-extended-probe.cjs --check`. 30fps 42초, 3개 원본 구매 정책. s1 첫 구매 21.7333초, 1회 구매 정책의 기준선 Fish 잔액 역전 25.9333초(약4.2초 뒤). 반복 구매 정책은 생산량이 증가하더라도 42초 내 잔액 역전이 없었다. 정상 유저 입력이나 정확한 경제 전 범위 투자회수기간으로 해석 금지.

## 최초 Prestige 앞 s1/s2/s3 원본 해금 조건 (2026-12-11)

[원본 VM 22개 경계 실험](../../reports/shark-first-prestige-dependency-20261211.md) · [원본 관측 JSON](first-prestige-dependency-samples.json) · `node games/shark/first-prestige-dependency-probe.cjs --check`. 세 강화의 최초 해금/가격은 s1 Lv.3/Fish100, s2 Lv.7/Fish1e6, s3 Lv.15/Fish1e21. Prestige 원본 조건은 누적 Fish1e36. 모든 테스트는 주입 상태의 원본 함수 경계로, 실제 Lv.7/15/Prestige 도달 경로·시간이나 신규 M3를 검증한 것은 아니다.
